# Coding and verification guide

Load this guide when writing, modifying or testing code, including prototypes. It is not required for planning, research or grilling sessions.

User instructions take precedence over generic skill defaults.

- No Markdown notes embedded in code. Keep source self-explanatory and place necessary explanatory documentation in separate files.
- Use cheap, automatable functional tests. Leave visual testing, screenshot inspection and aesthetic feedback to the user unless explicitly instructed otherwise.
- Develop for analysts working on laptops and desktop PCs. Mobile layouts and mobile viewport checks are not current requirements. Choose checks from the product context rather than applying a generic responsive-web checklist.

## Checks

Run `./prototypes/check.sh` from the repository root for both analytical suites. It reads the checked-in evidence. Regenerate evidence only when the exercise inputs or logic change, then review the diff.

Run `./check.sh` for application type checking and tests. CI runs the same command.

## Chart and metadata changes

1. Check the affected variants in the [chart catalogue](research/chart-build-criteria.json) and identify the reviewed metadata, eligible calculations, and controls the change touches.
2. Pair calculation checks with a representative analyst path from prepared data and reviewed metadata to the reachable chart or control. Prefer an existing example and extend its check where possible. Exercise a withholding reason when the change affects eligibility. Use the [functional Chromium check](../README.md#move-through-the-investigation) when the behaviour depends on browser state, such as scrolling, restoring an expanded chart, or brushing.
3. Before closing each implementation ticket, have the change independently reviewed against the affected catalogue entries and the analyst path. Resolve gaps between what the rules permit and what the app exposes. Use the [integration audit](integration-verification.md#catalogue-audit) as a worked example.
