import unittest

from category_period import composition, operations, series_for, summarize


class PeriodEvidence(unittest.TestCase):
    def setUp(self):
        self.fixture = {'entities': [{'name': 'order', 'key_fields': ['id']}],
                        'measures': [{'field': 'price'}]}
        rows = [dict(month=m, group=g, id=i, price=p) for m, g, i, p in [
            ('2024-12', 'A', '1', '0'), ('2024-12', 'B', '1', '3'),
            ('2025-02', 'A', '2', ''), ('2025-02', 'B', '3', '5'),
            ('2025-03', 'A', '4', '2'), ('2025-03', 'C', '5', '6')]]
        self.groups = operations.aggregates(rows, ('month', 'group'), self.fixture)
        self.totals = operations.aggregates(rows, ('month',), self.fixture)

    def series(self, kind, inputs):
        return series_for(dict(operation=kind, inputs=inputs), self.groups, self.totals, self.fixture)

    def test_overlap_is_period_specific(self):
        series = self.series('entity_count', ['id'])
        self.assertEqual(series['2024-12']['whole'], 1)
        self.assertEqual(series['2024-12']['shares'], {})
        self.assertEqual(series['2025-02']['shares'], {'A': .5, 'B': .5})
        evidence = summarize(series)
        self.assertEqual(evidence['missing_periods'], 1)
        self.assertEqual(evidence['values']['with_interior'], 1)
        self.assertEqual(evidence['values']['every_calendar_period'], 0)
        self.assertEqual(evidence['shares']['both'], 0)
        self.assertEqual(evidence['shares']['at_least_two'], 1)

    def test_absence_undefined_and_zero_are_distinct(self):
        series = self.series('total', ['price'])
        self.assertEqual(series['2024-12']['shares']['A'], 0)
        self.assertIsNone(series['2025-02']['values']['A'])
        self.assertNotIn('B', series['2025-03']['values'])
        self.assertEqual(summarize(series)['values']['with_interior'], 0)
        self.assertEqual(summarize(series)['values']['first_only'], 1)
        self.assertEqual(summarize(series)['values']['last_only'], 1)

    def test_no_inferred_composition_or_second_endpoint(self):
        series = self.series('observation_average', ['price', 'valid:price'])
        self.assertEqual(series['2024-12']['composition'], 'nonadditive')
        self.assertNotIn('both', summarize({'2024-12': series['2024-12']})['values'])
        self.assertEqual(composition('total', {'A': -2, 'B': 3}, 1), 'signed')
        self.assertEqual(composition('total', {'A': 0}, 0), 'nonpositive_whole')
