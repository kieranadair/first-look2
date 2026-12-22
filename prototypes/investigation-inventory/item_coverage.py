"""Recorded support on a shared calendar for categorical time series and slopes."""
from collections import Counter
from datetime import date


def ordinal(period):
    parts = list(map(int, period.split('-')))
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return parts[0] * 12 + parts[1]
    return date(*parts).toordinal()


def calendar(first, last, grain):
    width = {'day': 10, 'month': 7, 'year': 4}[grain]
    for period in (first, last):
        padded = period + {'day': '', 'month': '-01', 'year': '-01-01'}[grain]
        if date.fromisoformat(padded).isoformat()[:width] != period:
            raise ValueError('Expected ISO periods matching the grain')
    if last < first:
        raise ValueError('End precedes start')
    for n in range(ordinal(first), ordinal(last) + 1):
        if grain == 'day':
            yield date.fromordinal(n).isoformat()
        elif grain == 'month':
            year, month = divmod(n - 1, 12)
            yield f'{year:04}-{month + 1:02}'
        else:
            yield f'{n:04}'


def cell_state(record, item, key):
    if record is None:
        return 'period_absent'
    if item not in record['values']:
        return 'item_absent'
    if record['values'][item] is None:
        return 'undefined'
    if key == 'shares' and item not in record['shares']:
        return 'share_' + record['composition']
    return 'observed'


def item_support(series, axis, item, key, zero_activity):
    derived_zeros = []
    runs = []
    gaps = {}
    endpoints = []
    previous = False
    for i, period in enumerate(axis):
        record = series.get(period)
        state = cell_state(record, item, key)
        if zero_activity and state in ('item_absent', 'period_absent'):
            if key == 'values' or (record and record['composition'] == 'partition'):
                state = 'zero_activity'
                derived_zeros.append(period)
        present = state in ('observed', 'zero_activity')
        if i in (0, len(axis) - 1):
            endpoints.append(dict(period=period, state=state,
                                  value=0 if state == 'zero_activity' else record[key].get(item) if record else None))
        if present:
            if previous:
                runs[-1][1] = period
            else:
                runs.append([period, period])
        else:
            gaps[period] = state
        previous = present
    available = [e['value'] is not None for e in endpoints]
    if len(axis) == 1:
        slope = 'single_period'
    elif all(available):
        slope = 'paired'
    elif any(available):
        slope = 'first_only' if available[0] else 'last_only'
    else:
        slope = 'neither'
    return dict(endpoints=endpoints, slope=slope, runs=runs, gaps=gaps,
                observed=len(axis) - len(gaps) - len(derived_zeros), derived_zeros=derived_zeros,
                interior=len(axis) - len(gaps) - sum(available))


def coverage(series, grain, bounds=None, *, absence_meaning='unknown', operation=None):
    zero_activity = absence_meaning == 'zero_activity' and operation in {
        'row_count', 'entity_count', 'valid_count', 'total'
    }
    if not series and not bounds:
        return {}
    first, last = bounds or (min(series), max(series))
    axis = list(calendar(first, last, grain))
    items = sorted({item for record in series.values() for item in record['values'] if item})
    result = dict(absence_meaning=absence_meaning, first=first, last=last, calendar_periods=len(axis))
    for key in ('values', 'shares'):
        support = {item: item_support(series, axis, item, key, zero_activity) for item in items}
        result[key] = dict(items=support,
                           slope_counts=dict(Counter(s['slope'] for s in support.values())),
                           full_span=sum(not s['gaps'] for s in support.values()),
                           paired_with_gaps=sum(s['slope'] == 'paired' and bool(s['gaps'])
                                                for s in support.values()))
    return result
