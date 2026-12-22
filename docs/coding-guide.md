# Coding and verification guide

Load this guide when writing, modifying or testing code, including prototypes. It is not required for planning, research or grilling sessions.

User instructions take precedence over generic skill defaults.

- No Markdown notes embedded in code. Keep source self-explanatory and place necessary explanatory documentation in separate files.
- Use cheap, automatable functional tests. Leave visual testing, screenshot inspection and aesthetic feedback to the user unless explicitly instructed otherwise.
- Develop for analysts working on laptops and desktop PCs. Mobile layouts and mobile viewport checks are not current requirements. Choose checks from the product context rather than applying a generic responsive-web checklist.

## Checks

On the prototype branch, run `./prototypes/check.sh` from the repository root for both analytical suites. It reads the checked-in evidence. Regenerate evidence only when the exercise inputs or logic change, then review the diff. Keep the prototype runner on that branch.

When the production project is established, give it one fast check command and run that same command in CI. Start with tests for metadata-driven eligibility of views and controls. Check numerical results as calculations are implemented.
