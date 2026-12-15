# sattinel-decoder

Decoder service for CubeSat telemetry frames. Turns raw frame bytes into named fields over a small HTTP interface.

## What it does

The service takes a satellite's raw telemetry frame and turns it into named fields, using the [satnogs-decoders](https://pypi.org/project/satnogs-decoders/) library. That is all it does. It does not convert values to units, check limits or analyse anything, and it keeps no data. The interface is described in [`docs/interface.md`](docs/interface.md).

## How to run the checks

You need Python 3.12 (the version is named in `.python-version`) and [uv](https://pypi.org/project/uv/).

```sh
make check
```

This installs the pinned tools from `uv.lock`, then runs:

- the style check (ruff),
- the type check (mypy, strict),
- the tests (pytest),
- a scan for secrets (detect-secrets).

The same checks run in public on every pull request.

How to run the service itself will be added when the decode addresses are built.

## Licence

Copyright the sattinel-decoder authors.

This program is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General Public License version 3, as published by the Free Software Foundation. See [`LICENSE`](LICENSE) for the full text.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU Affero General Public License for more details.

If you run a modified version of this service for users over a network, the licence requires you to offer them its source code.
