import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from generate import ROOT, generate_fixture, generate_population


def fixture():
    return {
        'dataset': 'example',
        'observation_meaning': 'observation',
        'entities': [{'name': 'entity', 'key_fields': ['key']}],
        'dimensions': ['group'],
        'measures': [{'field': 'value', 'sum_status': 'pass', 'mean_status': 'pass', 'evidence_refs': ['e-value']}],
        'time_fields': [],
        'evidence_refs': ['e-context'],
        'property_origin': 'test fixture',
    }


def population():
    return {'id': 'all', 'predicate': None, 'measure_fields': ['value']}


def find(result, kind, grouping=()):
    return next(o for o in result['operations'] if o['operation'] == kind and tuple(o['group_by']) == grouping)


class OperationInventoryTests(unittest.TestCase):
    def test_recorded_mean_uses_only_valid_measure_observations(self):
        rows = [{'key': str(i), 'group': 'A', 'value': v} for i, v in enumerate(['10', '20', '', 'bad', 'NaN', 'Infinity'])]
        result = generate_population(fixture(), population(), rows)
        self.assertEqual(find(result, 'row_count')['summary']['minimum'], 6)
        self.assertEqual(find(result, 'valid_count')['summary']['minimum'], 2)
        self.assertEqual(find(result, 'observation_average')['summary']['minimum'], 15)

    def test_missing_entity_identity_does_not_silently_approve_ratio(self):
        rows = [{'key': 'a', 'group': 'A', 'value': '10'}, {'key': '', 'group': 'A', 'value': '20'}]
        result = generate_population(fixture(), population(), rows)
        ratio = find(result, 'per_entity_average')
        self.assertEqual(ratio['status'], 'candidate')
        self.assertTrue(ratio['additional_prerequisites'])
        self.assertEqual(find(result, 'observation_average')['status'], 'derived_from_supplied_properties')

    def test_zero_entity_denominator_remains_undefined(self):
        rows = [{'key': '', 'group': 'A', 'value': '10'}]
        result = generate_population(fixture(), population(), rows)
        self.assertEqual(find(result, 'per_entity_average')['summary']['undefined_groups'], 1)

    def test_nonadditive_measure_can_have_a_recorded_mean(self):
        properties = fixture()
        properties['measures'][0]['sum_status'] = 'fail'
        result = generate_population(properties, population(), [{'key': 'a', 'group': 'A', 'value': '4'}])
        self.assertFalse(any(o['operation'] in {'total', 'per_entity_average'} for o in result['operations']))
        self.assertEqual(find(result, 'observation_average')['summary']['minimum'], 4)
        self.assertEqual(result['withheld_operations'][0]['status'], 'fail')

    def test_population_selection_preserves_literal_zero(self):
        selected = population()
        selected['predicate'] = {'field': 'group', 'operator': 'nonempty'}
        rows = [{'key': 'a', 'group': '', 'value': '99'}, {'key': 'b', 'group': 'B', 'value': '0'}]
        result = generate_population(fixture(), selected, rows)
        self.assertEqual(result['retained_row_count'], 1)
        self.assertEqual(find(result, 'total')['summary']['minimum'], 0)

    def test_source_hash_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / 'example.csv'
            path.write_text('key,group,value\na,A,10\n')
            properties = fixture()
            properties.update(source='example.csv', source_sha256='wrong', populations=[population()])
            with self.assertRaisesRegex(ValueError, 'snapshot'):
                generate_fixture(properties, root)

    def test_unknown_field_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / 'example.csv'
            path.write_text('key,group,value\na,A,10\n')
            properties = fixture()
            properties.update(source='example.csv', source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), populations=[population()])
            properties['dimensions'] = ['missing']
            with self.assertRaisesRegex(ValueError, 'unknown source field'):
                generate_fixture(properties, root)

    def test_inventory_matches_independent_superstore_arithmetic(self):
        inventory = json.loads((ROOT / 'docs/research/operation-inventory.json').read_text())
        result = next(d for d in inventory['datasets'] if d['dataset'] == 'tableau_superstore__orders')['populations'][0]
        with (ROOT / 'data/samples/flat/tableau_superstore__orders.csv').open(newline='') as source:
            rows = list(csv.DictReader(source))
        expected = sum(float(r['Sales']) for r in rows) / len({r['Order ID'] for r in rows})
        actual = next(o for o in result['operations'] if o['operation'] == 'per_entity_average' and not o['group_by'] and o['inputs'] == ['Sales', 'entity:order'])
        self.assertAlmostEqual(actual['summary']['minimum'], expected)

    def test_no_named_metric_is_required_and_count_ratios_are_not_shares(self):
        properties = fixture()
        properties['measures'][0]['field'] = 'renamed'
        selected = population()
        selected['measure_fields'] = ['renamed']
        result = generate_population(properties, selected, [{'key': 'a', 'group': 'A', 'renamed': '12'}])
        self.assertEqual(find(result, 'observation_average')['inputs'], ['renamed', 'valid:renamed'])
        self.assertTrue(all('not automatically a subset share' in o['interpretation'] for o in result['operations'] if o['operation'] == 'count_ratio'))


if __name__ == '__main__':
    unittest.main()
