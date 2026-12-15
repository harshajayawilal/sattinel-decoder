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

## How to run the service

```sh
uv sync --locked
SERVICE_COMMIT=$(git rev-parse HEAD) uv run --no-sync uvicorn sattinel_decoder.app:app --app-dir src --host 127.0.0.1 --port 8000
```

The service then answers on `http://127.0.0.1:8000`:

```sh
curl http://127.0.0.1:8000/v1/version
curl -X POST http://127.0.0.1:8000/v1/decode \
  -H 'Content-Type: application/json' \
  -d '{"decoder": "grbbeta", "frames": [{"id": "a1", "hex": "…"}]}'
```

`SERVICE_COMMIT` tells the service which commit it runs. Without it, the service reports `unknown`. `decoder` is the name of any decoder module in the pinned satnogs-decoders version, such as `grbbeta`. The addresses, errors and limits are in [`docs/interface.md`](docs/interface.md).

## Test data

`tests/data/grbbeta-frames.txt` holds real telemetry frames of the GRBBeta satellite, received by the [SatNOGS](https://satnogs.org) network and downloaded from the [SatNOGS DB](https://db.satnogs.org). They are used under the [Creative Commons Attribution-ShareAlike 4.0 licence (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/), with credit to SatNOGS and its station operators. The frames are unchanged; the file's comment lines give the download date. That file stays under CC BY-SA 4.0, not under the AGPLv3 that covers the code.

## Licence

Copyright the sattinel-decoder authors.

This program is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General Public License version 3, as published by the Free Software Foundation. See [`LICENSE`](LICENSE) for the full text.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU Affero General Public License for more details.

If you run a modified version of this service for users over a network, the licence requires you to offer them its source code.
