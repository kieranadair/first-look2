# Resume checkpoint — First Look

## Current state and next action

**The development session is closed.** All seven investigations in [spec #9](https://github.com/kieranadair/first-look2/issues/9) are implemented on `main`, and [integration ticket #26](https://github.com/kieranadair/first-look2/issues/26) is closed. At the verified app milestone `da6169f`, 115 app tests and the functional Chromium check passed. See the [integration evidence](integration-verification.md) and [GitHub Actions run](https://github.com/kieranadair/first-look2/actions/runs/51463314673).

**Resume from the owner's review or next request.** The owner assesses usefulness. Profile search, clustering, and a distinct period-to-period rate-of-change view remain candidates. Constant-price comparisons use a reviewed index in the uploaded table. External index acquisition remains open. The optional [OpenAI integration](../README.md#optional-model-assistance) was verified with controlled responses. A live API call remains unverified.

## On resume

1. Use `main`. Inspect the worktree and preserve existing edits. If Git reports a proxy connection failure on port 8080, retry the same command with escalated sandbox permissions and preserve proxy settings and TLS verification. If the checkout is empty, fetch `refs/heads/main:refs/remotes/origin/main` from origin. If local `main` is missing and origin maps only HEAD, use `git checkout --no-track -b main origin/main`.
2. Apply the [working decisions](product-conception.md#working-decisions) before asking a product question. Use the [decision map](https://github.com/kieranadair/first-look2/issues/1) for the rationale and the live GitHub issues for status.
3. For chart work, use the [catalogue](investigation-framework.md), [dataset properties](dataset-capabilities.md), and [build criteria](chart-build-policy.md). Follow the [coding and verification guide](coding-guide.md#chart-and-metadata-changes) for checks and review.
4. For commands and usage, see the [README](../README.md#run-first-look).

## Milestone handoff

1. Record the current result, open decisions, and next action at the top of this file. Link to the evidence and move superseded directions to the archive or Git history.
2. Check the diff and branch status. Run the checks that exercise the changed behaviour and record verified limits.
3. When publication is authorised, commit the reviewed files, push without force, and verify remote `main` matches the local commit. If work remains local, identify the unsynced changes.

For missing Matt Pocock skills, check the [upstream skills directory](https://github.com/mattpocock/skills/tree/main/skills).

## Historical material

The [pre-cleanup snapshot](https://github.com/kieranadair/first-look2/tree/12025ce76cce4424fd963ebe79610a917a62901b) preserves the earlier layout study, inventories, corpus, and planning notes. Use the current specification, documentation, and application checks when making changes.
