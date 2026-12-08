# sattinel-decoder: tasks

This file is the single tracker. A task's box is ticked in its own pull request, so merging makes it true.

## How to work a task

- One task is one branch and one pull request. Tasks are done in order, one at a time.
- A task with a part for the owner is not ticked in its own pull request. It is ticked in the next one, once the owner confirms.
- Read `docs/interface.md` before any task that touches the two addresses.
- A part marked **Owner** is done by the owner, outside the repository.
- No task fetches frames from SatNOGS, and no task needs a key.
- A point that `docs/interface.md` leaves open goes to the owner as two or three options with a recommendation.

## What the owner provides

| Needed for | What |
| --- | --- |
| D-2 | A small file of real GRBBeta frames as hexadecimal text, placed in `tests/data/`, with the date they were downloaded from SatNOGS |

## Tasks

- [ ] **D-1 · Skeleton and check command** (**Owner**: protect `main` once the checks run on pull requests)
  - Done when: `make check` runs the style check, the type check, the tests and a scan for secrets, and passes. One file names the Python version. Dependencies are pinned. The same checks run in public on every pull request. The README says what the service does and how to run it, and carries the AGPLv3 notice. The licence file is unchanged.
- [ ] **D-2 · Decode and version addresses**
  - After: D-1.
  - Done when: both addresses of `docs/interface.md` work with satnogs-decoders pinned to one version. Tests decode the real GRBBeta frames in `tests/data/`. A frame that cannot be decoded is an entry in the answer, with a test. Field names pass through unchanged and the service converts nothing. The README credits SatNOGS for the frames under CC BY-SA 4.0. The open points in `docs/interface.md` are settled with the owner and written into that file.
- [ ] **D-3 · Container that reports its commit**
  - After: D-2.
  - Done when: a container image builds in the public test run, and the running container answers the version address with the commit it was built from and the library version. Containers cannot be built inside the local sandbox, so the public test run is where this is proven.
