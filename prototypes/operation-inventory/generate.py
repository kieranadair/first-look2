import csv
import hashlib
import itertools
import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / 'docs/research/dataset-property-fixtures.json'
OUTPUT = ROOT / 'docs/research/operation-inventory.json'


def finite_number(value):
    import math
    try:
        number = float(value)
    except (ValueError, TypeError):
        return None
    return number if math.isfinite(number) else None


def population_rows(rows, predicate):
    if predicate is None:
        return rows
    field = predicate['field']
    if predicate['operator'] == 'empty':
        return [r for r in rows if r[field] == '']
    if predicate['operator'] == 'nonempty':
        return [r for r in rows if r[field] != '']
    raise ValueError('unsupported population predicate')


def aggregates(rows, grouping, fixture):
    buckets = defaultdict(list)
    for row in rows:
        buckets[tuple(row[field] for field in grouping)].append(row)
    result = {}
    for key, members in buckets.items():
        values = {'rows': len(members)}
        for entity in fixture['entities']:
            keys = entity['key_fields']
            values['entity:' + entity['name']] = len({tuple(r[f] for f in keys) for r in members if all(r[f] != '' for f in keys)})
        for measure in fixture['measures']:
            field = measure['field']
            numbers = [n for r in members if (n := finite_number(r[field])) is not None]
            values['valid:' + field] = len(numbers)
            values['sum:' + field] = sum(numbers)
        result[key] = values
    return result


def summarise(values):
    present = [v for v in values if v is not None]
    return {
        'groups': len(values),
        'defined_groups': len(present),
        'undefined_groups': len(values) - len(present),
        'minimum': min(present) if present else None,
        'maximum': max(present) if present else None,
        'distinct_result_values': len(set(present)),
    }


def generate_population(fixture, population, rows):
    rows = population_rows(rows, population['predicate'])
    contexts = [()]
    contexts += [(field,) for field in fixture['dimensions']]
    contexts += [tuple(entity['key_fields']) for entity in fixture['entities']]
    contexts = list(dict.fromkeys(contexts))
    active = [m for m in fixture['measures'] if m['field'] in population['measure_fields']]
    operations = []
    refusals = []
    for measure in active:
        if measure['sum_status'] != 'pass':
            refusals.append({'operation': 'total', 'field': measure['field'], 'status': measure['sum_status'], 'evidence_refs': measure['evidence_refs']})
    for grouping in contexts:
        groups = aggregates(rows, grouping, fixture)
        entries = list(groups.values())
        group_label = 'all records' if not grouping else ', '.join(grouping)

        def emit(kind, label, inputs, values, evidence, prerequisites=None):
            identity = [fixture['dataset'], population['id'], list(grouping), kind, inputs]
            identifier = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()[:20]
            operations.append({
                'id': identifier,
                'operation': kind,
                'label': label,
                'group_by': list(grouping),
                'group_description': group_label,
                'inputs': inputs,
                'summary': summarise(values),
                'evidence_refs': sorted(set(fixture['evidence_refs'] + evidence)),
                'additional_prerequisites': prerequisites or [],
                'status': 'candidate' if prerequisites else 'derived_from_supplied_properties',
                'interpretation': {
                    'count_ratio': 'Ratio of observed aggregate counts; not automatically a subset share or mean membership per entity',
                    'observation_average': 'Arithmetic mean of valid recorded observations of this field',
                    'per_entity_average': 'Sum divided by the distinct entity count in this population; not a mean of precomputed group means',
                }.get(kind, 'Literal operation on the stated source population and grouping'),
            })

        emit('row_count', 'Count of ' + fixture['observation_meaning'] + ' records', [], [g['rows'] for g in entries], [])
        counts = [('rows', 'source record count')]
        for entity in fixture['entities']:
            ref = 'entity:' + entity['name']
            counts.append((ref, 'distinct ' + entity['name'] + ' count'))
            emit('entity_count', 'Count distinct ' + entity['name'], entity['key_fields'], [g[ref] for g in entries], [])
        for measure in active:
            field = measure['field']
            emit('valid_count', 'Count valid ' + field, [field], [g['valid:' + field] for g in entries], measure['evidence_refs'])
            if measure['mean_status'] == 'pass':
                values = [g['sum:' + field] / g['valid:' + field] if g['valid:' + field] else None for g in entries]
                emit('observation_average', 'Mean recorded ' + field, [field, 'valid:' + field], values, measure['evidence_refs'])
            if measure['sum_status'] != 'pass':
                continue
            emit('total', 'Sum ' + field, [field], [g['sum:' + field] if g['valid:' + field] else None for g in entries], measure['evidence_refs'])
            for entity in fixture['entities']:
                denominator = 'entity:' + entity['name']
                values = [g['sum:' + field] / g[denominator] if g[denominator] and g['valid:' + field] else None for g in entries]
                prerequisites = []
                if any(finite_number(r[field]) is not None and any(r[key] == '' for key in entity['key_fields']) for r in rows):
                    prerequisites.append('numerator includes values without complete denominator entity identity; establish compatible inclusion policy')
                emit('per_entity_average', field + ' per ' + entity['name'], [field, denominator], values, measure['evidence_refs'], prerequisites)
        for (numerator, a), (denominator, b) in itertools.permutations(counts, 2):
            values = [g[numerator] / g[denominator] if g[denominator] else None for g in entries]
            emit('count_ratio', a + ' / ' + b, [numerator, denominator], values, [])
    return {
        'population_id': population['id'],
        'predicate': population['predicate'],
        'retained_row_count': len(rows),
        'grouping_contexts': [list(c) for c in contexts],
        'operations': operations,
        'withheld_operations': refusals,
    }


def generate_fixture(fixture, root=ROOT):
    path = root / fixture['source']
    if hashlib.sha256(path.read_bytes()).hexdigest() != fixture['source_sha256']:
        raise ValueError('source snapshot mismatch')
    with path.open(newline='', encoding='utf-8') as source:
        reader = csv.DictReader(source)
        rows = list(reader)
        fields = set(reader.fieldnames)
    referenced = set(fixture['dimensions'] + fixture['time_fields'])
    referenced.update(m['field'] for m in fixture['measures'])
    referenced.update(f for e in fixture['entities'] for f in e['key_fields'])
    if not referenced <= fields:
        raise ValueError('unknown source field')
    return {
        'dataset': fixture['dataset'],
        'source_sha256': fixture['source_sha256'],
        'property_origin': fixture['property_origin'],
        'populations': [generate_population(fixture, population, rows) for population in fixture['populations']],
        'source_time_fields': fixture['time_fields'],
        'scope_note': 'Aggregate/ratio logic exercise only. No temporal bucketing, component-ratio generation, chart flags or ranking is implemented.',
    }


def main():
    fixtures = json.loads(FIXTURES.read_text())
    inventories = [generate_fixture(f) for f in fixtures['fixtures']]
    operations = [o for d in inventories for p in d['populations'] for o in p['operations']]
    result = {
        'status': 'throwaway executable operation inventory from supplied properties, not automated classification or a complete chart engine',
        'property_input': str(FIXTURES.relative_to(ROOT)),
        'datasets': inventories,
        'totals': {
            'datasets': len(inventories),
            'generated_assignments': len(operations),
            'derived_from_supplied_properties': sum(o['status'] == 'derived_from_supplied_properties' for o in operations),
            'candidates_with_additional_prerequisites': sum(o['status'] == 'candidate' for o in operations),
        },
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result['totals']))


if __name__ == '__main__':
    main()
