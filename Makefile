# `make check` runs every check. The public pull request run calls it too.

# uv keeps its cache inside the repository, so the sandbox can write it.
UV_CACHE_DIR ?= $(CURDIR)/.cache/uv
export UV_CACHE_DIR
# Use the Python already installed. Never download one.
UV_PYTHON_DOWNLOADS := never
export UV_PYTHON_DOWNLOADS

RUN := uv run --no-sync

# Recipes run in bash, so a pipe can be told to fail when any part fails.
SHELL := /bin/bash

.PHONY: check sync lint format types test secrets

check: sync lint format types test secrets

sync:
	uv sync --locked

lint:
	$(RUN) ruff check .

format:
	$(RUN) ruff format --check .

types:
	$(RUN) mypy

test:
	$(RUN) pytest

# Scans every file git tracks or would track. uv.lock is left out:
# its hashes look like secrets.
secrets:
	set -o pipefail; git ls-files -z --cached --others --exclude-standard \
	  | xargs -0 $(RUN) detect-secrets-hook --baseline .secrets.baseline --exclude-files '^uv\.lock$$'
