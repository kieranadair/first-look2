"""Inspect recorded C05/C06 support without selecting a product endpoint policy."""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from item_coverage import coverage, ordinal

from evaluate import ROOT, POLICY, operation_values, operations, parse_date

RESEARCH = ROOT / 'docs/research'


def composition(kind, cells, whole):
    if kind not in {'row_count', 'entity_count', 'total', 'valid_count'}:
        return 'nonadditive'
    if '' in cells or whole is None or None in cells.values():
        return 'incomplete'
    if kind == 'entity_count' and sum(cells.values()) > whole:
        return 'overlap'
    if min(cells.values()) < 0:
        return 'signed'
    if whole <= 0:
        return 'nonpositive_whole'
    if not math.isclose(math.fsum(cells.values()), whole, rel_tol=1e-8):
        return 'unreconciled'
    return 'partition'


def series_for(operation, groups, totals, fixture):
    cells = defaultdict(dict)
    for (period, item), value in operation_values(operation, groups, fixture).items():
        cells[period][item] = value
    series = {}
    for (period,), whole in sorted(operation_values(operation, totals, fixture).items()):
        values = cells[period]
        state = composition(operation['operation'], values, whole)
        series[period] = dict(values=values, whole=whole, composition=state,
                              shares={k: v / whole for k, v in values.items()}
                              if state == 'partition' else {})
    return series


def summarize(series):
    periods = sorted(series)
    if not periods:
        return {'periods': 0}
    first, last = periods[0], periods[-1]
    result = dict(periods=len(periods), first=first, last=last,
                  missing_periods=ordinal(last) - ordinal(first) + 1 - len(periods),
                  composition=dict(Counter(s['composition'] for s in series.values())),
                  undefined_cells=sum(v is None for s in series.values() for v in s['values'].values()),
                  unnamed_cells=sum('' in s['values'] for s in series.values()))
    for key in ('values', 'shares'):
        support = Counter()
        def items(period):
            return {k for k, v in series[period][key].items() if k and v is not None}
        for period in periods:
            support.update(items(period))
        stats = dict(at_least_two=sum(n >= 2 for n in support.values()),
                     at_least_three=sum(n >= 3 for n in support.values()))
        if first != last:
            start, end = items(first), items(last)
            paired = start & end
            stats.update(both=len(paired), first_only=len(start - end), last_only=len(end - start),
                         with_interior=sum(support[k] > 2 for k in paired),
                         every_calendar_period=sum(support[k] == ordinal(last) - ordinal(first) + 1
                                                   for k in paired))
        result[key] = stats
    return result


def inspect(fixture, inventory, detail=None):
    path = ROOT / fixture['source']
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != fixture['source_sha256'] or digest != inventory['source_sha256']:
        raise ValueError('source/property/inventory snapshot mismatch')
    if not fixture['time_fields'] or not fixture['dimensions']:
        yield dict(dataset=fixture['dataset'], source_sha256=digest,
                   unassigned='time' if not fixture['time_fields'] else 'dimension')
        return
    with path.open(newline='', encoding='utf-8') as source:
        rows = list(csv.DictReader(source))
    for population in inventory['populations']:
        pid = population['population_id']
        config = next(p for p in fixture['populations'] if p['id'] == pid)
        selected = operations.population_rows(rows, config['predicate'])
        by_dimension = defaultdict(list)
        for op in population['operations']:
            if len(op['group_by']) == 1 and op['group_by'][0] in fixture['dimensions']:
                if not detail or op['id'] == detail[0]:
                    by_dimension[op['group_by'][0]].append(op)
        if not by_dimension:
            continue
        for field in fixture['time_fields']:
            if detail and field != detail[1]:
                continue
            parsed = [(r, parse_date(r[field])) for r in selected]
            dates = [dt.date().isoformat() for _, dt in parsed if dt]
            for grain in POLICY['temporal_grains']:
                if detail and grain != detail[2]:
                    continue
                width = {'day': 10, 'month': 7, 'year': 4}[grain]
                period_key = object()
                dated = [dict(r) for r, dt in parsed if dt]
                for row, day in zip(dated, dates):
                    row[period_key] = day[:width]
                totals = operations.aggregates(dated, (period_key,), fixture)
                for dimension, ops in by_dimension.items():
                    groups = operations.aggregates(dated, (period_key, dimension), fixture)
                    context = dict(dataset=fixture['dataset'], source_sha256=digest, population=pid,
                                   time_field=field, time_process=fixture.get('time_process'),
                                   grain=grain, dimension=dimension, dated_rows=len(dated),
                                   undated_rows=len(selected)-len(dated), earliest=min(dates, default=None),
                                   latest=max(dates, default=None))
                    results = []
                    for op in ops:
                        series = series_for(op, groups, totals, fixture)
                        result = dict(operation_id=op['id'], operation=op['operation'], inputs=op['inputs'],
                                      status=op['status'], evidence_refs=op['evidence_refs'],
                                      support=summarize(series))
                        if detail:
                            result['observations'] = series
                            result['absence_meaning'] = fixture.get('absence_meaning', 'unknown')
                        results.append(result)
                    yield dict(**context, operations=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--detail', nargs=3, metavar=('GROUPED_OPERATION_ID', 'TIME_FIELD', 'GRAIN'))
    parser.add_argument('--range', nargs=2, metavar=('FIRST', 'LAST'), dest='bounds')
    args = parser.parse_args()
    if args.bounds and not args.detail:
        parser.error('--range requires --detail')
    fixtures = json.loads((RESEARCH / 'dataset-property-fixtures.json').read_text())['fixtures']
    inventory = json.loads((RESEARCH / 'operation-inventory.json').read_text())['datasets']
    index = {d['dataset']: d for d in inventory}
    records = [r for f in fixtures for r in inspect(f, index[f['dataset']], args.detail)
               if not args.detail or 'operations' in r]
    if not records:
        parser.error('No matching dimension operation, time field and grain')
    if args.detail:
        operation = records[0]['operations'][0]
        try:
            operation['coverage'] = coverage(
                operation['observations'], args.detail[2], args.bounds,
                absence_meaning=operation['absence_meaning'], operation=operation['operation'])
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(records[0], indent=2, allow_nan=False))
    else:
        output = RESEARCH / 'category-period-support.jsonl'
        output.write_text(''.join(json.dumps(r, allow_nan=False) + '\n' for r in records))
        print(len(records), 'contexts including unassigned roles')


if __name__ == '__main__':
    main()
