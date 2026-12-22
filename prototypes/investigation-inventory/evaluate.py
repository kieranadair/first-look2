import csv
import hashlib
import importlib.util
import itertools
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('operation_generator', ROOT / 'prototypes/operation-inventory/generate.py')
operations = importlib.util.module_from_spec(spec)
spec.loader.exec_module(operations)
CRITERIA = json.loads((ROOT / 'docs/research/chart-build-criteria.json').read_text())
RULES = {r['investigation_id']: r for r in CRITERIA['rows']}
POLICY = json.loads((ROOT / 'docs/research/investigation-exercise-policy.json').read_text())


def result(value, reason):
    return {'result': value, 'reason': reason}


def all_true(flags):
    if any(f['result'] is False for f in flags):
        return 'fail'
    if any(f['result'] is None for f in flags):
        return 'unresolved'
    return 'pass'


def binding(identifier, context, outcomes):
    rule = RULES[identifier]
    if len(outcomes) != len(rule['required_flags']):
        raise ValueError('criterion count mismatch for ' + identifier)
    flags = [{'flag_id': f['flag_id'], **outcome} for f, outcome in zip(rule['required_flags'], outcomes)]
    status = all_true(flags)
    shared = [
        {'flag_id': 'roles_assigned', **result(context.get('roles_assigned', True), 'Roles are supplied by scoped property fixtures, not inferred by this evaluator')},
        {'flag_id': 'population_and_grain_defined', **result(True, 'Source population and input/output grain are declared in the binding')},
        {'flag_id': 'calculation_supported', **result(context.get('calculation_supported', True), 'Operation uses supplied capabilities; operation-level prerequisite holds propagate')},
        {'flag_id': 'support_satisfies_policy', **result(status != 'fail', 'Binding-specific support flags below apply; unresolved requirements remain unresolved')},
        {'flag_id': 'required_policy_defined', **result(None if status == 'unresolved' else True, 'Explicit exercise policy is used; method-specific omissions stay unresolved')},
    ]
    status = all_true(flags + shared)
    identity = json.dumps([identifier, context], sort_keys=True)
    return {
        'id': hashlib.sha256(identity.encode()).hexdigest()[:20],
        'investigation_id': identifier,
        'section': rule['section'],
        'context': context,
        'common_flags': shared,
        'specific_flags': flags,
        'status': status,
        'build': status == 'pass',
        'policy_ref': 'investigation-exercise-policy.json',
    }


def operation_values(operation, groups, fixture):
    output = {}
    for key, values in groups.items():
        kind = operation['operation']
        inputs = operation['inputs']
        if kind == 'row_count':
            value = values['rows']
        elif kind == 'entity_count':
            name = next(e['name'] for e in fixture['entities'] if e['key_fields'] == inputs)
            value = values['entity:' + name]
        elif kind == 'valid_count':
            value = values['valid:' + inputs[0]]
        elif kind == 'total':
            value = values['sum:' + inputs[0]] if values['valid:' + inputs[0]] else None
        elif kind == 'observation_average':
            value = values['sum:' + inputs[0]] / values[inputs[1]] if values[inputs[1]] else None
        elif kind == 'per_entity_average':
            value = values['sum:' + inputs[0]] / values[inputs[1]] if values[inputs[1]] and values['valid:' + inputs[0]] else None
        elif kind == 'count_ratio':
            value = values[inputs[0]] / values[inputs[1]] if values[inputs[1]] else None
        else:
            raise ValueError('unsupported operation')
        output[key] = value
    return output


def parse_date(value):
    for parser in [datetime.fromisoformat, lambda v: datetime.strptime(v, '%m/%d/%Y'), lambda v: datetime.strptime(v, '%m/%d/%Y %I:%M:%S %p')]:
        try:
            return parser(value)
        except ValueError:
            pass
    return None


def source_vectors(rows, field, group=None):
    groups = defaultdict(list)
    for row in rows:
        value = operations.finite_number(row[field])
        if value is not None:
            groups[row[group] if group else 'all'].append(value)
    return dict(groups)


def dependent_hierarchy(a, b, paths):
    return any(a in path and b in path for path in paths)


def categorical_candidates(fixture, population, rows, output):
    cache = {}
    for operation in population['operations']:
        grouping = tuple(operation['group_by'])
        if not grouping:
            continue
        if grouping not in cache:
            cache[grouping] = operations.aggregates(rows, grouping, fixture)
        values = operation_values(operation, cache[grouping], fixture)
        valid = [v for v in values.values() if v is not None]
        context = {'dataset': fixture['dataset'], 'population': population['population_id'], 'grain': list(grouping), 'operation_id': operation['id'], 'operation': operation['operation'], 'inputs': operation['inputs'], 'group_count': len(values), 'calculation_supported': None if operation['status'] == 'candidate' else True, 'evidence_refs': operation['evidence_refs']}
        is_self_count = operation['operation'] == 'entity_count' and set(operation['inputs']) == set(grouping)
        useful = len(values) >= 2 and bool(valid) and not is_self_count
        reason = 'At least two groups and a defined non-tautological operation are required'
        output.append(binding('C02', context, [result(useful, reason), result(True, 'Generated denominator and source population are retained'), result(True, 'Actual values, labels and independent measure scales are specified')]))
        additive = operation['operation'] in {'row_count', 'valid_count', 'entity_count', 'total'}
        whole = operation_values(operation, operations.aggregates(rows, (), fixture), fixture).get(())
        partition = additive and whole is not None and abs(sum(valid) - whole) <= 1e-8 * max(1, abs(whole))
        positive = bool(valid) and min(valid) >= 0 and whole is not None and whole > 0
        output.append(binding('C01', context, [result(useful and len(values) <= POLICY['bar_max_items'], 'Exercise bar presentation uses at most 20 items'), result(partition, 'Group contributions must partition the stated whole; overlap or ratios do not'), result(positive if not valid or min(valid) >= 0 else None, 'Ordinary composition uses nonnegative contributions and a positive whole; signed presentation remains open'), result(True, 'Percentage, nominal rank/natural order and plotted-peer reference policies are explicit')]))
        output.append(binding('C03', context, [result(partition and positive, 'Treemap areas require a nonnegative additive partition'), result(True, 'Standalone dimensions need no invented hierarchy; supplied paths retain identity'), result(useful and len(values) >= POLICY['treemap_min_items'], 'Exercise large-set treemap presentation starts above 20 items'), result(True, 'No secondary colour metric is required for the base view')]))
        output.append(binding('C04', context, [result(useful and additive, 'Rank one valid contribution per selected item'), result(None, 'Tie/band construction and concentration encoding remain unspecified'), result(positive if positive else None, 'Signed/zero-total concentration handling remains unspecified')]))
    return cache


def distribution_candidates(fixture, population, rows, output, cache):
    active = [m for m in fixture['measures'] if m['field'] in next(p for p in fixture['populations'] if p['id'] == population['population_id'])['measure_fields']]
    for measure in active:
        field = measure['field']
        values = source_vectors(rows, field).get('all', [])
        context = {'dataset': fixture['dataset'], 'population': population['population_id'], 'grain': 'source observation', 'field': field, 'valid_observations': len(values), 'evidence_refs': measure['evidence_refs']}
        for identifier in ['D01', 'D02', 'D04']:
            output.append(binding(identifier, context, [result(bool(values), 'Meaningful finite source values are retained'), result(True, 'Population and measurement positions remain unchanged'), result(True, 'Exercise quantile/bin/stack/whisker policies are explicit; no source exclusion')]))
        output.append(binding('D03', {**context, 'presentation': 'single-distribution frequency polygon'}, [result(bool(values), 'An ungrouped frequency polygon needs meaningful finite observations, not categorical groups'), result(True, 'Shared bin and measurement-scale policy applies to this one distribution'), result(True, 'Count/percentage denominator refers to its retained observations'), result(True, 'Ungrouped polygon is an explicit prepared presentation')]))
        for dimension in fixture['dimensions']:
            grouped = source_vectors(rows, field, dimension)
            sizes = [len(v) for v in grouped.values()]
            grouped_context = {**context, 'group_by': dimension, 'nonempty_groups': len(grouped), 'group_support': {'minimum_n': min(sizes) if sizes else 0, 'maximum_n': max(sizes) if sizes else 0, 'singleton_groups': sum(n == 1 for n in sizes), 'zero_support_groups': len({r[dimension] for r in rows}) - len(grouped)}, 'presentation': 'overlay' if len(grouped) <= 5 else 'facets', 'available_group_pairings': len(grouped) * (len(grouped) - 1) // 2, 'assignment_family': 'all combinations of the recorded supported groups, no top-K shortlist'}
            supported = len(grouped) >= 2
            for identifier in ['D03', 'D05', 'D07', 'D08', 'D09', 'D10']:
                count = len(RULES[identifier]['required_flags'])
                outcomes = [result(supported, 'At least two nonempty empirical distributions of the same measure are available')]
                outcomes += [result(True, 'Same-field unit compatibility; explicit exercise common-bin/axis, proportional rank, empirical-tail/singleton and difference-direction conventions; group n is retained') for _ in range(count - 1)]
                output.append(binding(identifier, grouped_context, outcomes))
    for operation in population['operations']:
        grouping = tuple(operation['group_by'])
        if not grouping or operation['operation'] in {'valid_count', 'count_ratio'}:
            continue
        if any(tuple(e['key_fields']) == grouping for e in fixture['entities']):
            if operation['operation'] == 'entity_count' and set(operation['inputs']) == set(grouping):
                continue
            values = [v for v in operation_values(operation, cache[grouping], fixture).values() if v is not None]
            context = {'dataset': fixture['dataset'], 'population': population['population_id'], 'grain': list(grouping), 'operation_id': operation['id'], 'valid_observations': len(values), 'calculation_supported': None if operation['status'] == 'candidate' else True, 'evidence_refs': operation['evidence_refs']}
            output.append(binding('D01', context, [result(bool(values), 'One calculated value per identified entity'), result(True, 'Aggregation grain is explicit; source observations are not duplicated'), result(True, 'All values retained with exercise rank/quartile convention')]))
    return active


def relationship_candidates(fixture, population, rows, active, output):
    fields = [m['field'] for m in active]
    for a, b in itertools.combinations(fields, 2):
        pairs = [(x, y) for row in rows if (x := operations.finite_number(row[a])) is not None and (y := operations.finite_number(row[b])) is not None]
        context = {'dataset': fixture['dataset'], 'population': population['population_id'], 'grain': 'source observation', 'fields': [a, b], 'paired_observations': len(pairs), 'evidence_refs': sorted({ref for m in active if m['field'] in [a, b] for ref in m['evidence_refs']})}
        valid = len(pairs) >= 2
        output.append(binding('R01', context, [result(valid, 'Meaningful numeric fields share source-row pairing and at least two valid pairs'), result(True, 'Pairwise valid/missing population is measured'), result(True, 'Independent units and point identities remain explicit; no aggregation or sampling')]))
        variable_x = len({x for x, _ in pairs}) >= 2
        output.append(binding('R02', context, [result(valid and variable_x, 'A straight-line fit requires valid pairs and nonconstant predictor'), result(True, 'Exercise fit is ordinary least squares on recorded pairs without inferential claims'), result(True, 'No observation exclusion or influence-comparison variant is activated')]))
        output.append(binding('R03', context, [result(valid and variable_x, 'Paired support and predictor variation measured'), result(None, 'Nonlinear smoother and parameters have not been selected'), result(True, 'Underlying points retained')]))
        positive = bool(pairs) and all(x > 0 and y > 0 for x, y in pairs)
        output.append(binding('R04', {**context, 'transform': 'log both axes'}, [result(valid, 'Base paired relationship'), result(positive, 'Ordinary logarithm requires positive values on both transformed axes'), result(None, 'A mathematically defined log domain does not itself establish useful transform meaning'), result(True, 'Source rows are preserved; no silent removal')]))
        output.append(binding('R05', context, [result(valid, 'Base paired relationship'), result(None, 'Density adaptation/default choice is not implemented by this exercise'), result(True, 'Common axes for group comparison; no data removal'), result(True, 'No implicit point-grain change')]))
        for da, db in itertools.combinations(fixture['dimensions'], 2):
            redundant = dependent_hierarchy(da, db, fixture.get('hierarchies', []))
            group_pairs = defaultdict(int)
            for row in rows:
                if operations.finite_number(row[a]) is not None and operations.finite_number(row[b]) is not None:
                    group_pairs[(row[da], row[db])] += 1
            output.append(binding('X03', {**context, 'facet_dimensions': [da, db], 'observed_facets': len(group_pairs), 'facets_with_at_least_two_pairs': sum(n >= 2 for n in group_pairs.values())}, [result(valid and not redundant, 'Compatible paired fields within nonredundant categorical combinations'), result(True, 'Per-facet support is measured; sparse facets are retained, not fitted automatically'), result(True, 'Common comparison domains and category order are specified')]))
    for da, db in itertools.combinations(fixture['dimensions'], 2):
        occupied = len({(r[da], r[db]) for r in rows})
        redundant = dependent_hierarchy(da, db, fixture.get('hierarchies', []))
        context = {'dataset': fixture['dataset'], 'population': population['population_id'], 'grain': [da, db], 'calculation': 'source row count', 'observed_combinations': occupied, 'evidence_refs': fixture['evidence_refs']}
        output.append(binding('X01', context, [result(occupied >= 2, 'Joint groups with valid source-record counts'), result(True, 'Only observed groups are counted; absence is not silently zero-filled'), result(not redundant, 'Parent-child levels are not treated as independent crossed dimensions'), result(True, 'Panels share group identities and count scales')]))
        grouped_values = operations.aggregates(rows, (da, db), fixture)
        calculations = [{'operation': 'row_count', 'inputs': [], 'defined_groups': len(grouped_values)}]
        for entity in fixture['entities']:
            calculations.append({'operation': 'entity_count', 'inputs': entity['key_fields'], 'defined_groups': len(grouped_values)})
        for measure in active:
            field = measure['field']
            support = [g['valid:' + field] for g in grouped_values.values()]
            if measure['mean_status'] == 'pass':
                calculations.append({'operation': 'observation_average', 'inputs': [field, 'valid:' + field], 'defined_groups': sum(n > 0 for n in support), 'minimum_valid_observations': min(support) if support else 0, 'maximum_valid_observations': max(support) if support else 0})
            if measure['sum_status'] == 'pass':
                calculations.append({'operation': 'total', 'inputs': [field], 'defined_groups': sum(n > 0 for n in support), 'minimum_valid_observations': min(support) if support else 0, 'maximum_valid_observations': max(support) if support else 0})
        output.append(binding('X02', {**context, 'calculations': calculations}, [result(occupied >= 2 and len(calculations) >= 2 and not redundant, 'Explicit generated counts/totals/recorded means share the same nonredundant joint keys'), result(True, 'Defined-group and field-specific valid support are recorded for every generated calculation'), result(True, 'Category order is shared and differing units/scales are labelled')]))


def temporal_candidates(fixture, population, rows, active, output):
    if not fixture['time_fields']:
        return
    base_ops = [o for o in population['operations'] if not o['group_by'] and o['operation'] != 'valid_count']
    for time_field in fixture['time_fields']:
        parsed = [(r, parse_date(r[time_field])) for r in rows if r[time_field] != '']
        parsed = [(r, dt) for r, dt in parsed if dt is not None]
        days = {dt.date() for _, dt in parsed}
        process = fixture.get('time_process')
        clock = any(dt.hour or dt.minute or dt.second for _, dt in parsed)
        for grain in POLICY['temporal_grains']:
            period_rows = []
            for row, dt in parsed:
                period = dt.strftime({'day': '%Y-%m-%d', 'month': '%Y-%m', 'year': '%Y'}[grain])
                period_rows.append({**row, '__period': period})
            grouped = operations.aggregates(period_rows, ('__period',), fixture)
            for operation in base_ops:
                series = operation_values(operation, grouped, fixture)
                values = [v for v in series.values() if v is not None]
                context = {'dataset': fixture['dataset'], 'population': population['population_id'], 'grain': grain, 'time_field': time_field, 'operation_id': operation['id'], 'operation': operation['operation'], 'periods': len(series), 'defined_periods': len(values), 'coverage': 'recorded periods; absence/exposure unknown, no zero-fill', 'calculation_supported': None if process == 'unknown' or operation['status'] == 'candidate' else True, 'evidence_refs': operation['evidence_refs']}
                enough = len(values) >= 2
                output.append(binding('T01', context, [result(None if process == 'unknown' else True, 'Time-role interpretation is supplied; financial date role remains unresolved'), result(enough, 'Temporal comparison needs at least two observed periods'), result(True, 'Only recorded aggregate points with explicit gaps; no fabricated continuity or complete-coverage claim'), result(True, 'Day/month/year bucketing never creates finer source observations')]))
                output.append(binding('T02', context, [result(enough, 'Valid observed series is required'), result(True, 'Window is three recorded period values, not three arbitrary calendar durations'), result(len(values) >= 3, 'Three-value trailing full-window policy; missing periods are not generated'), result(True, 'Original observations remain present')]))
                output.append(binding('T03', context, [result(enough, 'Comparable recorded period values'), result(True, 'Low/mean/high refer to plotted values at this grain'), result(True, 'Reference scope is this recorded span; no generic filter rebasing')]))
                output.append(binding('T05', context, [result(None, 'Temporal percentage denominator/design is still unresolved'), result(None, 'Cannot infer the intended numerator/whole from arithmetic alone'), result(None, 'Signed/zero/reference policy depends on that definition')]))
                base = next(iter(sorted(series.items())), (None, None))[1]
                relative = operation['operation'] in {'row_count', 'entity_count', 'total'}
                output.append(binding('T07', context, [result(True if relative else None, 'Counts and supported totals have a ratio-scale interpretation; other derived quantities need their own scoped determination'), result(base is not None and base > 0, 'Each series starts from its first recorded positive nonzero baseline'), result(None if base is not None and base <= 0 else True, 'Negative/zero baseline interpretation is not invented'), result(True, 'Index100 is labelled separately from growth or inflation')]))
                output.append(binding('T08', context, [result(False if not enough else (True if relative else None), 'Relative change requires comparable ratio-scale period values; non-count/total interpretations are not rejected merely for being unimplemented'), result(None, 'Previous-calendar-period and partial-period comparison policy remains unresolved'), result(None, 'Zero/negative and missing-period policy has not been selected')]))
                for identifier in ['C05', 'C06']:
                    output.append(binding(identifier, context, [result(None, 'An endpoint item-composition binding needs a categorical series assignment; that construction is not executed in this slice'), result(None, 'Category identity and endpoint-whole construction not executed'), result(None, 'Completeness/entrant/exit or intermediate-share policy not executed')]))
        cycle_context = {'dataset': fixture['dataset'], 'population': population['population_id'], 'grain': 'recorded daily values × recurring position', 'time_field': time_field, 'observed_days': len(days), 'evidence_refs': fixture['evidence_refs']}
        for identifier in ['T10', 'T11']:
            n = len(RULES[identifier]['required_flags'])
            outcomes = [result(len(days) >= 14, 'Exercise recurring-cycle support checks at least two recorded weeks')]
            outcomes += [result(None, 'Comparable exposure and period/cycle calculation need explicit acquisition; no missing day becomes zero') for _ in range(n - 1)]
            output.append(binding(identifier, cycle_context, outcomes))
        coordinates = {(dt.date().isoformat(), dt.hour) for _, dt in parsed}
        output.append(binding('T12', {**cycle_context, 'coordinates': 'recorded date × recorded hour', 'observed_cells': len(coordinates)}, [result(clock, 'A non-midnight clock component must actually be recorded'), result(process == 'event_record', 'Cell counts use recorded event rows, not inferred continuous measurements'), result(len(days) >= 2 and len({dt.hour for _, dt in parsed}) >= 2, 'Observed matrix spans multiple dates and hours'), result(True, 'Unobserved cells remain unobserved; recorded clock calendar, no timezone conversion')]))
        output.append(binding('T13', cycle_context, [result(bool(parsed), 'Actual timestamp/value pairs exist'), result(False if process == 'event_record' else (True if process == 'irregular_measurement' else None), 'Measurement connection policy is a process interpretation, not a test of unequal date spacing'), result(True, 'No intermediate observations are generated')]))
        for measure in active:
            context = {**cycle_context, 'field': measure['field'], 'input_grain': 'source observations within periods'}
            for identifier in ['T04', 'D06']:
                output.append(binding(identifier, context, [result(len(days) >= 2, 'Source observations exist on multiple dates'), result(None, 'Within-period/group support and changing-population comparison not evaluated here'), result(True, 'Explicit min/max whiskers and empirical quartiles; no exclusion')]))
        for identifier in ['T06', 'T09', 'T14', 'T15']:
            n = len(RULES[identifier]['required_flags'])
            outcomes = [result(len(base_ops) >= 2, 'Multiple generated temporal operation candidates exist')]
            outcomes += [result(None, 'Multi-series alignment/scaling or method-specific policy has not been executed') for _ in range(n - 1)]
            output.append(binding(identifier, cycle_context, outcomes))


def spatial_and_profile_candidates(fixture, population, rows, active, output):
    context = {'dataset': fixture['dataset'], 'population': population['population_id'], 'grain': 'declared geographic/profile population', 'evidence_refs': fixture['evidence_refs']}
    places = fixture.get('geography', [])
    for identifier in ['G01', 'G02']:
        output.append(binding(identifier, {**context, 'locations': places}, [result(bool(places), 'A spatial role must exist'), result(None if places else False, 'No reliable geometry/CRS matching was established in this exercise'), result(None if places else False, 'Selected mapped calculation and scale depend on location support'), result(None if places else False, 'Matching coverage and overlap policy require actual geometry')]))
    output.append(binding('T16', context, [result(None if any('monetary' in m['quantity_kind'] or m['quantity_kind'] == 'candidate_balance' for m in active) else False, 'Monetary basis/currency must be established for inflation'), result(None, 'No suitable price-index context selected'), result(None, 'No index coverage/frequency mapping executed'), result(True, 'Nominal input remains preserved')]))
    raw_context = {**context, 'grain': 'source observation', 'identity': 'input snapshot hash plus source row position', 'profile_count': len(rows), 'numeric_fields': [m['field'] for m in active], 'scalar_attributes': fixture['dimensions']}
    raw_coherent = len(rows) >= 2 and len(active) + len(fixture['dimensions']) >= 2
    for identifier in ['M01', 'M02', 'M03', 'R06']:
        n = len(RULES[identifier]['required_flags'])
        supported = raw_coherent if identifier != 'R06' else len(rows) >= 2 and len(active) >= 2
        output.append(binding(identifier, raw_context, [result(supported, 'A declared source observation can be a profile; a business entity aggregate is not mandatory'), *[result(True, 'Original row identity, raw values and scalar categories retained; explicit exercise scale/order/brush/filter policies') for _ in range(n - 1)]]))
    for identifier in ['M04', 'M05']:
        n = len(RULES[identifier]['required_flags'])
        output.append(binding(identifier, raw_context, [result(raw_coherent, 'A coherent source-observation profile is available'), *[result(None, 'Search/similarity representation and method not selected') for _ in range(n - 1)]]))
    for entity in fixture['entities']:
        grouping = tuple(entity['key_fields'])
        profile_ops = [o for o in population['operations'] if tuple(o['group_by']) == grouping and not (o['operation'] == 'entity_count' and o['inputs'] == entity['key_fields']) and o['operation'] not in {'valid_count', 'count_ratio'}]
        varied = [o for o in profile_ops if o['summary']['distinct_result_values'] >= 2]
        records = defaultdict(list)
        for row in rows:
            if all(row[k] != '' for k in grouping):
                records[tuple(row[k] for k in grouping)].append(row)
        if records and all(len(group) == 1 for group in records.values()):
            profile_ops = [o for o in profile_ops if o['operation'] != 'row_count']
            varied = [o for o in profile_ops if o['summary']['distinct_result_values'] >= 2]
        scalar = [field for field in fixture['dimensions'] if all(len({r[field] for r in group}) == 1 for group in records.values())]
        ctx = {**context, 'grain': list(grouping), 'entity': entity['name'], 'profile_count': len(records), 'numeric_operation_ids': [o['id'] for o in profile_ops], 'varying_numeric_operation_ids': [o['id'] for o in varied], 'scalar_attributes': scalar, 'calculation_supported': None if any(o['status'] == 'candidate' for o in profile_ops) else True}
        coherent = len(records) >= 2 and len(profile_ops) + len(scalar) >= 2
        for identifier in ['M01', 'M02', 'M03', 'R06']:
            if identifier == 'R06':
                outcomes = [result(len(records) >= 2 and len(profile_ops) >= 2, 'Table lens needs multiple meaningful quantitative columns at one entity grain'), result(True, 'All selected numeric columns are generated at the same grouping'), result(True, 'Stable entity rows move together under sorting'), result(True, 'Independent column scales and initial source ordering are explicit')]
            elif identifier == 'M01':
                outcomes = [result(coherent, 'Mixed profiles can combine numeric attributes and verified scalar categories'), result(True, 'Numeric attributes and verified scalar categories share the declared entity grain'), result(True, 'Explicit exercise axis order, domains, categorical spacing, gap and density policies')]
            elif identifier == 'M02':
                outcomes = [result(coherent, 'Coherent mixed profiles retain stable entity keys'), result(True, 'Ranges on numeric axes and category selections are meaningful predicates'), result(True, 'Nonselected profiles remain at context opacity; original domains retained')]
            else:
                outcomes = [result(coherent, 'Predicates and profiles share entity grain'), result(True, 'This operation is explicitly for closer inspection, not replacing a comparison'), result(True, 'Original domains/reference population retained; active predicates and reset specified')]
            output.append(binding(identifier, ctx, outcomes))
        for identifier in ['M04', 'M05']:
            n = len(RULES[identifier]['required_flags'])
            output.append(binding(identifier, ctx, [result(coherent, 'Coherent underlying profiles'), *[result(None, 'Search/similarity representation and method not selected') for _ in range(n - 1)]]))


def evaluate_fixture(fixture, inventory, root=ROOT):
    path = root / fixture['source']
    if hashlib.sha256(path.read_bytes()).hexdigest() != fixture['source_sha256'] or inventory['source_sha256'] != fixture['source_sha256']:
        raise ValueError('source/property/inventory snapshot mismatch')
    with path.open(newline='', encoding='utf-8') as source:
        rows = list(csv.DictReader(source))
    output = []
    for population in inventory['populations']:
        config = next(p for p in fixture['populations'] if p['id'] == population['population_id'])
        selected = operations.population_rows(rows, config['predicate'])
        cache = categorical_candidates(fixture, population, selected, output)
        active = distribution_candidates(fixture, population, selected, output, cache)
        relationship_candidates(fixture, population, selected, active, output)
        temporal_candidates(fixture, population, selected, active, output)
        spatial_and_profile_candidates(fixture, population, selected, active, output)
    covered = {b['investigation_id'] for b in output}
    for identifier in RULES.keys() - covered:
        reason = 'No time field' if identifier.startswith('T') or identifier in {'C05', 'C06', 'D06'} else 'No required dimension, measure pairing, entity or grouping assignment'
        output.append(binding(identifier, {'dataset': fixture['dataset'], 'population': 'dataset scope', 'grain': 'unassigned', 'roles_assigned': False, 'evidence_refs': fixture['evidence_refs']}, [result(False, reason) for _ in RULES[identifier]['required_flags']]))
    counts = Counter(b['status'] for b in output)
    return {'dataset': fixture['dataset'], 'source_sha256': fixture['source_sha256'], 'bindings': output, 'summary': dict(counts), 'passing_family_sizes': {'note': 'Distribution pair selectors represent every pair among their explicitly supported groups; they are not top-K samples'}}


def main():
    fixtures = json.loads((ROOT / 'docs/research/dataset-property-fixtures.json').read_text())['fixtures']
    inventory = {d['dataset']: d for d in json.loads((ROOT / 'docs/research/operation-inventory.json').read_text())['datasets']}
    datasets = [evaluate_fixture(f, inventory[f['dataset']]) for f in fixtures]
    counts = Counter(b['status'] for d in datasets for b in d['bindings'])
    artifact = {'status': 'executable exercise of investigation flags; scoped fixture interpretations and explicit trial policies, not a production evaluator', 'criteria': 'chart-build-criteria.json', 'policy': 'investigation-exercise-policy.json', 'all_passing_bindings_included': True, 'datasets': datasets, 'totals': dict(counts), 'limits': ['Factorised group-pair families retain all supported pairs rather than materialising every pair record', 'Some variants have measured failures or explicit unresolved methods and prerequisites', 'No chart rendering; passing under trial policy is not product design approval', 'Crossed-category and temporal assignments currently cover declared example operation families, not every possible combination']}
    (ROOT / 'docs/research/investigation-inventory.json').write_text(json.dumps(artifact, indent=2) + '\n')
    print(json.dumps({'datasets': len(datasets), 'totals': dict(counts)}))


if __name__ == '__main__':
    main()
