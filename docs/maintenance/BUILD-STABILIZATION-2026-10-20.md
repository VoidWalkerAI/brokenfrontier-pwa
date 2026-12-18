# Build stabilization — BUILD-STAB-20261020

Date: 2026-10-20
Status: Prepared on an isolated branch; merge, deployment, and field acceptance are not performed by this change.

## Authorization and baseline

Michael David Miller authorized preparation of the build stabilization changes in the Mobile Development Brief conversation on October 20, 2026.

Repository: `VoidWalkerAI/brokenfrontier-pwa`
Target branch: `main`
Inspected source commit: `4185cf03158bf3aae8172f4d64c7489f54e2b873`

## Problem and change

GitHub is moving `ubuntu-latest` from Ubuntu 24.04 to Ubuntu 26.04 during October 19–November 19, 2026. Pin 1 job to `ubuntu-24.04` so the workflows do not inherit that major OS change automatically.

- `.github/workflows/build-bump.yml`

This pins the OS release, not an immutable runner image. GitHub still updates the Ubuntu 24.04 image, and existing action tags and dependency constraints keep their existing behavior.

## Scope and validation boundary

The refreshed change pins runners and repairs the existing build/cache bump to match current website code. A read-only validation job runs on pull requests and main pushes. Only the existing main-push bump job has contents:write permission; it runs after validation, stages exactly index.html and service-worker.js, and uses a normal non-force push. Application/game source is unchanged in this PR; merging to main retains the existing automatic version-commit behavior and now advances the actual service-worker cache counter. This work does not merge the branch, publish an app, deploy a service, flash firmware, or establish field acceptance.

Local validation compares parsed workflow structure before and after: the workflow, build-bump helper, isolated checks and maintenance documentation are the allowed changes. Runner labels must be `ubuntu-24.04`. Remote source is read back after writing. Existing GitHub event rules determine whether CI runs; the pull request checks/run history are the authority for compiler and test results. A runner-label pin alone is not a claim of passing CI.

Deployment, release-signing, and automatic version-bump workflows are not manually dispatched for validation. Any workflow limited to pushes on its target branch cannot be runtime-verified from this preparation branch without a separate approved trigger change or test dispatch.

## Resume point

Review this maintenance-only diff and available CI results before merging into `main`. Prepare a separate Ubuntu 26.04 compatibility test when migration is desired; do not remove this pin merely because the label migration completes. Existing product work orders and release/field acceptance states retain their authority.

Source: https://github.blog/changelog/2026-09-17-ubuntu-26-generally-available-and-latest-migration/

## Refresh — November 19, 2026

- Rechecked main `4185cf03158bf3aae8172f4d64c7489f54e2b873`.
- The old workflow targets `const BUILD` in service-worker.js, but the current file uses `CACHE_NAME = "brokenfrontier-cache-v56"`; the old replacement is a no-op.
- The helper validates both current markers before writing either file, then increments the page build and cache versions independently. Current dry-run plan: page 9 to 10; cache 56 to 57.
- Read-only CI covers check mode, independent counters, missing/duplicate/obsolete markers, isolation from original files, JavaScript syntax and manifest JSON.
- Both runner jobs are pinned to Ubuntu 24.04. The bump job only runs on main pushes after validation; PR checks do not commit, push, or deploy.
- Merging this PR triggers the existing main workflow, which will commit updated page/cache counters. GitHub Pages may also publish the merged website through its existing integration.
- Current run evidence is maintained in [PR #3](https://github.com/VoidWalkerAI/brokenfrontier-pwa/pull/3). Gameplay, browser offline behavior and saved-game compatibility are not established by these workflow checks.

