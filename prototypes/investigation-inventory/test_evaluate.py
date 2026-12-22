import copy
import json
import unittest

from evaluate import ROOT, RULES, all_true, binding, evaluate_fixture, result


class InvestigationInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = json.loads((ROOT / 'docs/research/investigation-inventory.json').read_text())
        cls.datasets = {d['dataset']: d for d in cls.inventory['datasets']}
        cls.operations = {o['id']: o for d in json.loads((ROOT / 'docs/research/operation-inventory.json').read_text())['datasets'] for p in d['populations'] for o in p['operations']}

    def test_unknown_is_not_a_pass_and_evidence_failure_dominates(self):
        self.assertEqual(all_true([result(True, 'yes'), result(None, 'missing')]), 'unresolved')
        self.assertEqual(all_true([result(False, 'contradiction'), result(None, 'missing')]), 'fail')

    def test_operation_prerequisites_cannot_be_hidden_by_specific_passes(self):
        candidate = binding('C02', {'calculation_supported': None}, [result(True, 'test')] * 3)
        self.assertFalse(candidate['build'])
        self.assertEqual(candidate['status'], 'unresolved')

    def test_registry_criteria_and_all_seven_dataset_coverages_match(self):
        for dataset in self.datasets.values():
            self.assertEqual({b['investigation_id'] for b in dataset['bindings']}, set(RULES))
            for item in dataset['bindings']:
                self.assertEqual([f['flag_id'] for f in item['specific_flags']], [f['flag_id'] for f in RULES[item['investigation_id']]['required_flags']])
                self.assertEqual(item['build'], all(f['result'] is True for f in item['specific_flags'] + item['common_flags']))

    def test_order_membership_overlap_blocks_only_composition(self):
        dataset = self.datasets['tableau_superstore__orders']
        def find(chart, dimension):
            return next(b for b in dataset['bindings'] if b['investigation_id'] == chart and b['context'].get('grain') == [dimension] and b['context'].get('operation') == 'entity_count' and b['context'].get('inputs') == ['Order ID'])
        self.assertEqual(find('C01', 'Category')['status'], 'fail')
        self.assertEqual(find('C02', 'Category')['status'], 'pass')
        self.assertEqual(find('C01', 'Region')['status'], 'pass')

    def test_date_only_contacts_do_not_pass_hourly_heatmap(self):
        contacts = [b for b in self.datasets['rwfd_call_center']['bindings'] if b['investigation_id'] == 'T12']
        encounters = [b for b in self.datasets['rwfd_hospital_er']['bindings'] if b['investigation_id'] == 'T12']
        self.assertTrue(contacts)
        self.assertTrue(all(b['status'] == 'fail' for b in contacts))
        self.assertTrue(any(b['build'] for b in encounters))

    def test_single_date_supply_does_not_pass_trend(self):
        candidates = [b for b in self.datasets['rwfd_supply_chain__orderlist']['bindings'] if b['investigation_id'] == 'T01']
        self.assertTrue(candidates)
        self.assertTrue(all(not b['build'] for b in candidates))

    def test_missing_geometry_is_unresolved_not_a_fabricated_map(self):
        point = next(b for b in self.datasets['wow_bike_sharing__free_bike_status']['bindings'] if b['investigation_id'] == 'G02')
        self.assertEqual(point['status'], 'unresolved')
        self.assertFalse(point['build'])

    def test_unexecuted_endpoint_assignment_is_not_a_data_failure(self):
        endpoints = [b for b in self.datasets['tableau_superstore__orders']['bindings'] if b['investigation_id'] == 'C05']
        self.assertTrue(endpoints)
        self.assertTrue(all(b['status'] == 'unresolved' for b in endpoints))

    def test_paired_distribution_families_keep_all_group_pairings(self):
        comparison = next(b for b in self.datasets['tableau_superstore__orders']['bindings'] if b['investigation_id'] == 'D08' and b['context'].get('field') == 'Sales' and b['context'].get('group_by') == 'Segment')
        self.assertEqual(comparison['context']['available_group_pairings'], 3)
        self.assertTrue(comparison['build'])

    def test_non_scalar_region_is_not_a_customer_profile_attribute(self):
        profiles = [b for b in self.datasets['tableau_superstore__orders']['bindings'] if b['investigation_id'] == 'M01' and b['context'].get('entity') == 'customer']
        self.assertTrue(profiles)
        self.assertNotIn('Region', profiles[0]['context']['scalar_attributes'])
        self.assertIn('Segment', profiles[0]['context']['scalar_attributes'])

    def test_stale_operation_snapshot_is_rejected(self):
        fixture = json.loads((ROOT / 'docs/research/dataset-property-fixtures.json').read_text())['fixtures'][0]
        operation_inventory = json.loads((ROOT / 'docs/research/operation-inventory.json').read_text())['datasets'][0]
        stale = copy.deepcopy(operation_inventory)
        stale['source_sha256'] = 'stale'
        with self.assertRaisesRegex(ValueError, 'snapshot'):
            evaluate_fixture(fixture, stale)

    def test_single_distribution_polygon_does_not_require_categories(self):
        polygon = next(b for b in self.datasets['wow_mortgage_rates__mortgage_rates']['bindings'] if b['investigation_id'] == 'D03' and b['context'].get('field') == '30 yr FRM')
        self.assertTrue(polygon['build'])

    def test_mixed_bike_profiles_are_not_rejected_as_a_table_lens(self):
        profile = next(b for b in self.datasets['wow_bike_sharing__free_bike_status']['bindings'] if b['investigation_id'] == 'M01')
        self.assertTrue(profile['build'])
        self.assertIn('vehicle_type_id', profile['context']['scalar_attributes'])
        lens = [b for b in self.datasets['wow_bike_sharing__free_bike_status']['bindings'] if b['investigation_id'] == 'R06']
        self.assertTrue(all(not b['build'] for b in lens))

    def test_observation_profiles_do_not_require_a_business_entity(self):
        profiles = [b for b in self.datasets['wow_mortgage_rates__mortgage_rates']['bindings'] if b['investigation_id'] == 'M01']
        self.assertTrue(any(b['build'] for b in profiles))

    def test_aligned_crossed_comparison_names_its_actual_calculations(self):
        crossed = next(b for b in self.datasets['tableau_superstore__orders']['bindings'] if b['investigation_id'] == 'X02' and b['context']['grain'] == ['Category', 'Segment'])
        self.assertTrue(crossed['build'])
        calculations = crossed['context']['calculations']
        self.assertTrue(any(c['operation'] == 'row_count' for c in calculations))
        self.assertTrue(any(c['operation'] == 'total' and c['inputs'] == ['Sales'] for c in calculations))
        self.assertTrue(all('defined_groups' in c for c in calculations))


if __name__ == '__main__':
    unittest.main()
