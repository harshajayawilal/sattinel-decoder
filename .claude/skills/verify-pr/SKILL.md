---
name: verify-pr
description: Run repo checks, export committed PR diff, and obtain SHA-bound reviewer approval.
---
1. **Resolve base and head.** Identify the actual target branch and SHA (the pull request's base, refreshed from the remote) and the candidate `HEAD` (`git rev-parse HEAD`). Make sure the working tree is clean (`git status --porcelain` is empty).
2. **Run checks first.** Execute `make check` inside the sandbox. Record the exact commands and which checks passed, failed, were skipped or were blocked. Never weaken or skip assertions to pass. If a check fails, fix it, commit on the feature branch and run the checks again. If the sandbox blocks a check, report the blocker with the exact command; do not work around it.
3. **Export the full patch.** Confirm `HEAD` has not changed since the checks ran, then run:
   `mkdir -p .claude/review && git diff <target-sha>...<head-sha> > .claude/review/pr.diff`
   The patch includes additions, edits and deletions. Never commit `.claude/review/pr.diff`.
4. **Spawn `reviewer`.** Pass `.claude/review/pr.diff`, the task, `<target-sha>`, `<head-sha>` and the exact check results.
5. **Re-review rule.** After fixes, commit, run the checks again, export the updated patch, and send the delta plus the earlier findings with the full updated patch available. Do a full re-review if the fix changes the interface, materially changes test coverage, or a rebase changes what is being reviewed.
6. **Verify the SHA.** Before reporting ready, verify that `git rev-parse HEAD` matches the `APPROVED <head-sha>` verdict.
7. **Hand off.** Put the task, target SHA, head SHA, check summary and verdict in the pull request description. Name any spec change and the owner's approval of it. The merge gate is the automated checks on the protected `main` branch; this skill is the pre-check.
