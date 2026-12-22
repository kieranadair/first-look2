import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
FLAT = ROOT / 'data/samples/flat'
OUTPUT = ROOT / 'docs/research/metadata-acquisition-trials.json'
CASES = [
    ('tableau_superstore__orders', ['Order Date', 'Ship Date'], [('Sub-Category', 'Category'), ('Order ID', 'Region'), ('Order ID', 'Category'), ('Customer ID', 'Region')], ['Row ID', 'Order ID', 'Customer ID', 'Product ID']),
    ('rwfd_hospital_er', ['date'], [], ['patient_id']),
    ('rwfd_financials', ['\ufeffMonth'], [], ['\ufeffMonth', 'Cost Center', 'Company']),
    ('wow_mortgage_rates__mortgage_rates', ['Date'], [], []),
    ('wow_bike_sharing__free_bike_status', [], [], ['bike_id']),
    ('rwfd_supply_chain__orderlist', ['Order Date'], [], ['Order ID']),
    ('rwfd_call_center', ['call_timestamp'], [], ['id']),
]


def numeric_profile(values):
    parsed = []
    for value in values:
        try:
            number = float(value)
        except ValueError:
            continue
        if math.isfinite(number):
            parsed.append(number)
    if not parsed:
        return None
    return {
        'finite_parse_count': len(parsed),
        'all_nonempty_parse_as_finite_numbers': len(parsed) == len(values),
        'minimum': min(parsed),
        'maximum': max(parsed),
        'negative_count': sum(v < 0 for v in parsed),
        'zero_count': sum(v == 0 for v in parsed),
    }


def date_profile(rows, field):
    values = [r[field] for r in rows if r[field] != '']
    candidates = []
    for name, parser in [
        ('ISO', datetime.fromisoformat),
        ('month/day/year', lambda value: datetime.strptime(value, '%m/%d/%Y')),
        ('month/day/year 12-hour', lambda value: datetime.strptime(value, '%m/%d/%Y %I:%M:%S %p')),
        ('day/month/year', lambda value: datetime.strptime(value, '%d/%m/%Y')),
    ]:
        parsed = []
        for value in values:
            try:
                parsed.append(parser(value))
            except ValueError:
                pass
        if len(parsed) != len(values) or not parsed:
            continue
        distinct = sorted(set(parsed))
        gaps = Counter((b - a).total_seconds() for a, b in zip(distinct, distinct[1:]))
        candidates.append({
            'parse': name,
            'minimum': min(parsed).isoformat(),
            'maximum': max(parsed).isoformat(),
            'distinct_timestamps': len(distinct),
            'distinct_dates': len({v.date() for v in parsed}),
            'non_midnight_count': sum(v.time().isoformat() != '00:00:00' for v in parsed),
            'most_common_observed_gaps_seconds': gaps.most_common(5),
        })
    return {'field': field, 'valid_full_column_parse_candidates': candidates, 'expected_cadence_and_absence_meaning': 'not established by this computation'}


def relationship_profile(rows, child, parent):
    mapping = defaultdict(set)
    missing = 0
    for row in rows:
        if row[child] == '' or row[parent] == '':
            missing += 1
        else:
            mapping[row[child]].add(row[parent])
    return {
        'child_or_entity': child,
        'parent_or_group': parent,
        'complete_pair_entities': len(mapping),
        'entities_with_multiple_groups': sum(len(groups) > 1 for groups in mapping.values()),
        'summed_group_distinct_entity_counts': sum(map(len, mapping.values())),
        'rows_with_missing_pair': missing,
        'claim_scope': 'observed complete pairs in this input only; not a declared hierarchy or business constraint',
    }


def profile_case(name, dates, relationships, identities):
    path = FLAT / (name + '.csv')
    with path.open(newline='', encoding='utf-8') as source:
        reader = csv.DictReader(source)
        fields = reader.fieldnames
        rows = list(reader)
    profiles = {}
    for field in fields:
        values = [r[field] for r in rows]
        nonempty = [value for value in values if value != '']
        counts = Counter(nonempty)
        profiles[field] = {
            'empty_count': len(values) - len(nonempty),
            'distinct_nonempty': len(counts),
            'literal_None_count': counts['None'],
            'numeric_candidate': numeric_profile(nonempty),
        }
    result = {
        'dataset': name,
        'relative_input': str(path.relative_to(ROOT)),
        'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'check_scope': 'all rows; empty string alone is treated as missing; no rows removed',
        'row_count': len(rows),
        'field_count': len(fields),
        'duplicate_full_rows_beyond_first': len(rows) - len({tuple(row[f] for f in fields) for row in rows}),
        'fields': profiles,
        'dates': [date_profile(rows, field) for field in dates],
        'relationship_checks': [relationship_profile(rows, *pair) for pair in relationships],
        'identity_candidates': {field: {'unique_and_complete': profiles[field]['empty_count'] == 0 and profiles[field]['distinct_nonempty'] == len(rows)} for field in identities},
    }
    if name == 'rwfd_financials':
        keys = ['\ufeffMonth', 'Cost Center', 'Company']
        result['proposed_composite_key'] = {'fields': keys, 'distinct_combinations': len({tuple(r[k] for k in keys) for r in rows})}
    if name == 'wow_bike_sharing__free_bike_status':
        result['coordinate_range_check'] = {
            'all_rows_in_lat_lon_ranges': all(-90 <= float(r['lat']) <= 90 and -180 <= float(r['lon']) <= 180 for r in rows),
            'crs': 'not established by numeric ranges',
        }
    return result


def main():
    results = [profile_case(*case) for case in CASES]
    OUTPUT.write_text(json.dumps({
        'status': 'computed evidence for manual design trials, not automated semantic inference or view selection',
        'semantic_inputs': 'Candidate date, entity and relationship fields are supplied in CASES; their intended business meanings are not inferred by this script.',
        'datasets': results,
    }, indent=2) + '\n')
    print(json.dumps({'datasets': len(results), 'total_rows_examined': sum(r['row_count'] for r in results), 'output': str(OUTPUT.relative_to(ROOT))}))


if __name__ == '__main__':
    main()
