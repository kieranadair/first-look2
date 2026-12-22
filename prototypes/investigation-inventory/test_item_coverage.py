import csv
import unittest
from collections import Counter, defaultdict

from category_period import ROOT, summarize
from item_coverage import calendar, coverage


def record(values, reason='nonadditive'):
    return dict(values=values, shares={}, composition=reason)


class CoverageTests(unittest.TestCase):
    def test_shared_endpoints_preserve_complete_and_sparse_items(self):
        series = {
            '2023-12': record({'A': 0, 'B': 4, 'C': 9}),
            '2024-01': record({'A': 2, 'C': None, 'D': 1, 'E': 2}),
            '2024-02': record({'A': 3, 'B': 5, 'D': 4}),
        }
        result = coverage(series, 'month')['values']
        self.assertEqual(result['slope_counts'], dict(paired=2, first_only=1, last_only=1, neither=1))
        items = result['items']
        self.assertEqual(items['A']['endpoints'][0]['value'], 0)
        self.assertEqual(items['A']['runs'], [['2023-12', '2024-02']])
        self.assertEqual(items['B']['runs'], [['2023-12', '2023-12'], ['2024-02', '2024-02']])
        self.assertEqual(items['B']['gaps'], {'2024-01': 'item_absent'})
        self.assertEqual(items['C']['gaps']['2024-01'], 'undefined')
        self.assertEqual(items['E']['interior'], 1)
        self.assertEqual(result['full_span'], summarize(series)['values']['every_calendar_period'])
        changed = coverage(series, 'month', ('2024-01', '2024-02'))['values']['items']
        self.assertEqual(changed['B']['slope'], 'last_only')
        self.assertEqual(changed['D']['slope'], 'paired')

    def test_metadata_controls_absence_without_changing_source(self):
        series = {'2020': dict(values={'A': 2}, shares={'A': 1}, composition='partition'),
                  '2022': dict(values={'A': None, 'B': 3}, shares={}, composition='incomplete')}
        for meaning in ('unknown', 'no_observation'):
            result = coverage(series, 'year', absence_meaning=meaning, operation='total')
            self.assertEqual(result['values']['items']['B']['slope'], 'last_only')
        result = coverage(series, 'year', absence_meaning='zero_activity', operation='total')
        b = result['values']['items']['B']
        self.assertEqual(b['slope'], 'paired')
        self.assertEqual(b['derived_zeros'], ['2020', '2021'])
        self.assertEqual(b['observed'], 1)
        self.assertEqual(result['values']['items']['A']['gaps'], {'2022': 'undefined'})
        self.assertEqual(result['shares']['items']['B']['derived_zeros'], ['2020'])
        self.assertNotIn('B', series['2020']['values'])
        means = coverage(series, 'year', absence_meaning='zero_activity', operation='observation_average')
        self.assertEqual(means['values']['items']['B']['slope'], 'last_only')

    def test_shared_hole_and_empty_boundary(self):
        series = {'2024-02-28': record({'A': 5}), '2024-03-01': record({'A': 1})}
        item = coverage(series, 'day', ('2024-02-28', '2024-03-02'))['values']['items']['A']
        self.assertEqual(item['gaps'], {'2024-02-29': 'period_absent', '2024-03-02': 'period_absent'})
        self.assertEqual(item['slope'], 'first_only')
        self.assertEqual(item['interior'], 1)
        single = coverage(series, 'day', ('2024-03-01', '2024-03-01'))
        self.assertEqual(single['values']['slope_counts'], {'single_period': 1})
        for bounds in [('2024-02', '2023-11'), ('2024-13', '2025-01'), ('2024', '2025')]:
            with self.assertRaises(ValueError):
                list(calendar(*bounds, 'month'))

    def test_unpaired_peers_stay_in_recorded_whole(self):
        series = {'2020': dict(values={'A': 1, 'B': 3}, shares={'A': .25, 'B': .75},
                               composition='partition'),
                  '2021': record({'A': 4, 'B': -2}, 'signed'),
                  '2022': dict(values={'A': 2}, shares={'A': 1}, composition='partition')}
        result = coverage(series, 'year')
        a = result['shares']['items']['A']
        self.assertEqual(a['endpoints'][0]['value'], .25)
        self.assertEqual(a['gaps'], {'2021': 'share_signed'})
        self.assertEqual(a['slope'], 'paired')
        self.assertEqual(result['values']['items']['A']['gaps'], {})

    def test_stocks_remove_one_company_month_in_memory(self):
        with (ROOT / 'data/samples/flat/wow_stocks.csv').open(newline='') as source:
            rows = list(csv.DictReader(source))
        counts = Counter((r['Company'], r['Date'][:7]) for r in rows)
        self.assertEqual({m for (_, m), n in counts.items() if n > 1}, {'2022-01'})
        series = defaultdict(lambda: record({}))
        for row in rows:
            month = row['Date'][:7]
            if month < '2022-01':
                self.assertEqual(counts[row['Company'], month], 1)
                series[month]['values'][row['Company']] = float(row['Close'])
        baseline = coverage(series, 'month')['values']
        self.assertEqual(baseline['full_span'], 4)
        del series['2020-03']['values']['Google']
        del series['2021-12']['values']['Tesla']
        after = coverage(series, 'month')['values']
        self.assertEqual(after['full_span'], 2)
        self.assertEqual(after['paired_with_gaps'], 1)
        self.assertEqual(after['items']['Google']['slope'], 'paired')
        self.assertEqual(after['items']['Tesla']['slope'], 'first_only')
        for name in ('Netflix', 'Facebook'):
            self.assertEqual(after['items'][name], baseline['items'][name])
