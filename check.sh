#!/bin/sh
set -eu
cd "$(dirname "$0")"
python -m mypy --ignore-missing-imports --follow-imports=skip investigation.py metadata_review.py interpretation.py comparisons.py contributions.py contribution_charts.py bars.py distributions.py distribution_charts.py geography.py geography_charts.py time_series.py time_charts.py category_changes.py category_change_charts.py temporal.py temporal_charts.py time_comparison.py time_comparison_charts.py time_patterns.py time_pattern_charts.py relationships.py relationship_charts.py crossings.py crossing_charts.py profiles.py profile_charts.py app.py
python -m pytest -q tests
