# Analytical experience: user review

## Chosen direction

**Variant A — Analytical Journal is the winner across the prototype.** Use its persistent sidebar, spacious sequential sections and overall organization as the baseline. Do not reopen the three-way layout choice without new evidence or user direction.

## Feedback to carry forward

- Chart density is generally good.
- Some related views should be boxed together as one comparison group rather than presented as separate cards. Small multiples are the explicit example; do not infer that every chart needs a shared container.
- Interactions still need substantial work, likely through chart-specific controls. The current buttons are attractive and well labelled; retain that quality while refining what each control does.
- Metadata review feels good so far. Preserve the direction and populate more information as the classification framework develops; the current fields do not exhaust the metadata contract.

This selects a layout direction, not finished interactions, complete metadata, a production stack or validated automated chart construction.

## Prototype under review

Private ChatGPT Site: https://first-look-layout-prototype.kieran-adair324288.chatgpt.site

Original source: `prototypes/analytical-experience/`. Published source: `/workspace/sites/first-look-prototype`. Deployment identity and version: `site-deployment.json`.

The Site currently retains all three layout studies; no post-review Site update has been deployed. Values come from the real Superstore corpus table, while semantic metadata is manually prepared. Representative views are not the full 48-investigation implementation.

## Revised prototype approach

The user has paused whole-app prototyping. The study established a good overall feel, but chart presentation, chart coverage and available options remain far from the intended experience. Do not treat representative views as sufficient coverage or narrow the remaining work to repairing individual buttons.

Continue through section-level prototypes, likely one per Few section, so each can address its full investigation flow, relevant charts, navigation, grouping, decisions and chart-specific controls. Analytical Journal remains the overall visual direction. The existing whole-app prototype is a reference, not the next build target.

The next Wayfinder step is to scope the variation-within-categorical-variables prototype from the existing catalogue before coding: account for every investigation family, its presentation and interactions, and the metadata needed to populate it. Subsequent section work should build on what is learned rather than presume a single universal control scheme.

The overall interaction decision remains open. The dedicated throwaway review-capture branch remains pending; the published Sites source is already committed separately.
