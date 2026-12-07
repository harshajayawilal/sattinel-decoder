---
name: verify-pr
description: Run repo checks, export committed PR diff, and obtain SHA-bound reviewer approval.
---
1. **Resolve base and head.** Refresh the target branch with `git fetch origin`. It runs outside the sandbox, so it asks for approval. Identify the target SHA (`git rev-parse origin/main`, or the pull request's actual base) and the candidate `HEAD` (`git rev-parse HEAD`). Make sure the working tree is clean (`git status --porcelain` is empty).
2. **Run checks first.** Execute `make check` inside the sandbox. If `make check` does not exist, stop: only task D-1 creates it. Record the exact commands and which checks passed, failed, were skipped or were blocked. Never weaken or skip assertions to pass. If a check fails, fix it, commit on the feature branch and run the checks again. If the sandbox blocks a check, report the blocker with the exact command; do not work around it.
3. **Export the full patch.** Confirm `HEAD` has not changed since the checks ran, then run:
   `mkdir -p .review && git diff <target-sha>...<head-sha> > .review/pr.diff`
   The patch includes additions, edits and deletions. Never commit `.review/pr.diff`.
4. **Spawn `reviewer`.** Pass `.review/pr.diff`, the task ID, `<target-sha>`, `<head-sha>` and the exact check results.
5. **Re-review rule.** After fixes, commit, run the checks again, export the updated patch, and send the delta plus the earlier findings with the full updated patch available. Do a full re-review if the fix changes the interface, materially changes test coverage, or a rebase changes what is being reviewed.
6. **Verify the SHA.** Before reporting ready, verify that `git rev-parse HEAD` matches the `APPROVED <head-sha>` verdict.
7. **Hand off.** Push the task branch (`git push -u origin <branch>`) and open the pull request (`gh pr create`). Both ask the owner for approval. Put the task ID, target SHA, head SHA, check summary and verdict in the pull request description. Name any change to the interface and the owner's approval of it. Never merge: the merge gate is the automated checks on the protected `main` branch, and the owner merges. This skill is the pre-check.
