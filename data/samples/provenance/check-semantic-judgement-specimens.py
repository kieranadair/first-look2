import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError


ROOT = Path(__file__).resolve().parents[3]
RESEARCH = ROOT / 'docs/research'
FIELD_LIST_KEYS = {
    'field_ids', 'group_by', 'key_field_ids', 'input_field_ids',
    'from_field_ids', 'to_field_ids', 'identity_field_ids',
    'scalar_attribute_field_ids', 'context_field_ids',
}


def resolve_pointer(value, pointer):
    for token in pointer.lstrip('/').split('/'):
        token = token.replace('~1', '/').replace('~0', '~')
        value = value[int(token)] if isinstance(value, list) else value[token]
    return value


def validate_references(value, fields, populations, judgement_ids):
    if isinstance(value, list):
        for item in value:
            validate_references(item, fields, populations, judgement_ids)
    elif isinstance(value, dict):
        for key, item in value.items():
            if key in FIELD_LIST_KEYS and not set(item) <= fields:
                raise ValueError('unknown field reference')
            if key in {'field_id', 'time_field_id'} and item is not None and item not in fields:
                raise ValueError('unknown scalar field reference')
            if key == 'population_id' and item not in populations:
                raise ValueError('unknown population')
            if key in {'depends_on_judgement_ids', 'calculation_judgement_ids'} and not set(item) <= judgement_ids:
                raise ValueError('unknown upstream judgement')
            validate_references(item, fields, populations, judgement_ids)


def validate_trace(trace, validator):
    request = trace['request']
    response = trace['response']
    validator.validate(response)
    for key in ['request_id', 'dataset_snapshot', 'evidence_revision']:
        if response[key] != request[key]:
            raise ValueError('stale or mismatched response')
    judgements = response['judgements']
    ids = [j['judgement_id'] for j in judgements]
    existing = set(request['existing_judgement_ids'])
    if len(ids) != len(set(ids)) or existing.intersection(ids):
        raise ValueError('duplicate judgement identity')
    evidence_ids = [e['id'] for e in request['evidence']]
    if len(evidence_ids) != len(set(evidence_ids)):
        raise ValueError('duplicate evidence identity')
    fields = set(request['fields'])
    populations = set(request['population_ids'])
    known_ids = set(ids) | existing
    validate_references(judgements, fields, populations, known_ids)
    local = {j['judgement_id']: j for j in judgements}
    checks = []
    for judgement in judgements:
        if judgement['kind'] not in request['allowed_judgement_kinds']:
            raise ValueError('unsolicited judgement kind')
        if not set(judgement['evidence_refs']) <= set(evidence_ids):
            raise ValueError('invented evidence')
        checks.extend(c['check_id'] for c in judgement['requested_checks'])
        if judgement['kind'] == 'profile_definition':
            for ref in judgement['value']['calculation_judgement_ids']:
                if ref in local and local[ref]['kind'] != 'calculation_candidate':
                    raise ValueError('profile calculation reference has wrong kind')
    if len(checks) != len(set(checks)):
        raise ValueError('duplicate check identity')
    visiting = set()
    visited = set()

    def visit(identifier):
        if identifier in existing or identifier in visited:
            return
        if identifier in visiting:
            raise ValueError('circular judgement dependency')
        visiting.add(identifier)
        for dependency in local[identifier]['depends_on_judgement_ids']:
            visit(dependency)
        visiting.remove(identifier)
        visited.add(identifier)

    for identifier in ids:
        visit(identifier)


def expect_rejection(trace, mutation, validator):
    changed = copy.deepcopy(trace)
    mutation(changed)
    try:
        validate_trace(changed, validator)
    except (ValueError, ValidationError):
        return
    raise AssertionError('invalid specimen accepted')


def main():
    schema = json.loads((RESEARCH / 'semantic-judgement.schema.json').read_text())
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    specimens = json.loads((RESEARCH / 'semantic-judgement-examples.json').read_text())
    trials = json.loads((RESEARCH / 'metadata-acquisition-trials.json').read_text())
    datasets = {d['dataset']: d for d in trials['datasets']}
    kinds = set()
    for trace in specimens['traces']:
        validate_trace(trace, validator)
        request = trace['request']
        dataset = datasets[request['dataset']]
        assert request['dataset_snapshot'] == dataset['sha256']
        assert set(request['fields']) <= set(dataset['fields'])
        for evidence in request['evidence']:
            assert evidence['origin'] == 'computed_observation'
            assert resolve_pointer(dataset, evidence['pointer']) == evidence['value']
        kinds.update(j['kind'] for j in trace['response']['judgements'])
    assert len(kinds) == 7
    base = specimens['traces'][0]
    mutations = [
        lambda t: t['response'].update(dataset_snapshot='stale'),
        lambda t: t['response'].update(evidence_revision=2),
        lambda t: t['response']['judgements'][0]['scope']['field_ids'].append('invented_field'),
        lambda t: t['response']['judgements'][0]['evidence_refs'].append('invented_evidence'),
        lambda t: t['request'].update(allowed_judgement_kinds=['temporal_meaning']),
        lambda t: t['response']['judgements'][0].pop('value'),
        lambda t: t['response']['judgements'][3]['requested_checks'][0].update(check_kind='execute_python'),
        lambda t: t['response']['judgements'][0]['depends_on_judgement_ids'].append('missing_judgement'),
        lambda t: t['response']['judgements'][0]['depends_on_judgement_ids'].append('j-count'),
    ]
    for mutation in mutations:
        expect_rejection(base, mutation, validator)
    semantic_error = copy.deepcopy(specimens['traces'][2])
    semantic_error['response']['judgements'][1]['value']['operation_template'] = 'sum'
    validate_trace(semantic_error, validator)
    assert datasets['rwfd_call_center']['dates'][0]['valid_full_column_parse_candidates'][0]['non_midnight_count'] == 0
    assert datasets['tableau_superstore__orders']['relationship_checks'][2]['entities_with_multiple_groups'] == 1717
    print(json.dumps({
        'valid_traces': len(specimens['traces']),
        'judgement_kinds_exercised': len(kinds),
        'rejected_invalid_exchanges': len(mutations),
        'evidence_values_match_trial_output': True,
        'semantic_error_can_pass_schema_and_reference_validation': True,
    }))


if __name__ == '__main__':
    main()
