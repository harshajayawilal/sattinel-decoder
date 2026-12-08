# sattinel-decoder: rules for coding agents

## What this repository is

A small public service, under AGPLv3, that turns a satellite's raw telemetry frame into named fields using the satnogs-decoders library. That is all it does.

## Before any work

- Read `TASKS.md` and `docs/interface.md` first.
- Work one task at a time. "Ticked" means ticked on `main`, after the owner has merged. After you open a pull request, stop. Start the next task only when the owner says the last one is merged, from an updated `main`.
- Take the first unticked task whose "After" tasks are all ticked. Tell the owner which task you picked.
- A task marked **Owner** with a note has a part only the owner can do. Build your part and open its pull request, but do not tick the box in it. Say exactly what is left. When the owner confirms, tick the box in your next pull request.

## Rules that never bend

1. **Decoding only.** No conversion to units, no limits, no alerts, no analysis, no storage. Field names pass through exactly as the library gives them.
2. **Nothing private comes in.** Never copy code, specs, settings or data from any private repository into this one. Everything here is public the moment it is pushed.
3. **The interface is fixed.** `docs/interface.md` is the reference: two addresses, `POST /v1/decode` and `GET /v1/version`. A frame that cannot be decoded is an entry in the answer, not a failed call. Changing the interface needs the owner's approval.
4. **Licence.** The repository carries the AGPLv3 licence file and notice. Any change made to satnogs-decoders is kept here, in the open. The library's version is pinned.
5. **No secrets and no data kept.** The service holds no key and stores nothing.
6. **Test data** is real public frames from SatNOGS, credited under CC BY-SA 4.0 in the README. The owner places them in `tests/data/`. Never fetch frames yourself, and never present an invented frame as a real one. Shell commands cannot reach any host under `satnogs.org`.
7. **No personal names.** Files here say "the owner". They name no person and no customer.

## The sandbox

- Shell commands run in a sandbox. They can write only inside this folder, and they can reach only the Python package registry.
- Prefer tools that install from PyPI. A tool that must be downloaded from any other host will be blocked. Report it and offer an alternative.
- `git push`, `git fetch`, `git pull` and `gh` run outside the sandbox, so each one asks the owner first.
- When the sandbox blocks something, report the exact command and message. Do not work around it. Containers cannot be built inside the sandbox.

## Git and verification

- Work on a feature branch named after the task, in lower case, for example `d-2-decode-addresses`.
- Stage explicit paths and inspect `git diff --cached` before committing.
- Tick the task's box in `TASKS.md` in a commit of its own on the task branch, before you run `/verify-pr`. Fix commits may follow it.
- Run `/verify-pr` before handing off. Never weaken or skip a test to get a pass. Task D-1 creates `make check`; in that task, create it before running `/verify-pr`.
- Push only your task branch, and open the pull request with `gh pr create`. Never push to `main` and never merge: the owner merges.
- The merge gate is the public automated checks on the protected `main` branch.

## When to interrupt the owner

These apply in every approval mode, including auto mode.

- The interface or the licence text would change, or `docs/interface.md` leaves a point open.
- A dependency would be added.
- The sandbox blocks a step.
- A protected approval prompt, or a blocker that three different attempts did not solve.

Otherwise keep going, and write plainly: short sentences, terms explained, no jargon.
