# sattinel-decoder: rules for coding agents

Based on Claude Code Lean v7.2, adapted on 7 Dec 2026.

## What this repository is

A small public service, under AGPLv3, that turns a satellite's raw telemetry frame into named fields using the satnogs-decoders library. That is all it does.

## Rules that never bend

1. **Decoding only.** No conversion to units, no limits, no alerts, no analysis, no storage. Field names pass through exactly as the library gives them.
2. **Nothing private comes in.** Never copy code, specs, settings or data from any private repository into this one. Everything here is public the moment it is pushed.
3. **The interface is fixed.** Two addresses: `POST /v1/decode` takes a decoder name and one frame or a list of frames as hexadecimal text, and returns the decoded fields or an error for each frame. `GET /v1/version` returns the service's commit and the satnogs-decoders version. A frame that cannot be decoded is an entry in the answer, not a failed call. Changing the interface needs the owner's approval.
4. **Licence.** The repository carries the AGPLv3 licence file and notice. Any change made to satnogs-decoders is kept here, in the open. The library's version is pinned.
5. **No secrets and no data kept.** The service holds no key and stores nothing.
6. **Test data** is real public frames from SatNOGS, credited under CC BY-SA 4.0 in the README.

## Git and verification

- Work on a feature branch. Stage explicit paths and inspect `git diff --cached` before committing.
- Run `/verify-pr` before handing off. Never weaken or skip a test to get a pass.
- The merge gate is the public automated checks on the protected `main` branch.
- The owner names the task to work on.

## When to interrupt the owner

- The interface or the licence text would change.
- A dependency would be added.
- A protected approval prompt, or a blocker that three different attempts did not solve.
