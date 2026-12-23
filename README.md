# MCP Tool Lint Action

[![CI](https://github.com/tidybytetools/mcp-tool-lint-action/actions/workflows/ci.yml/badge.svg)](https://github.com/tidybytetools/mcp-tool-lint-action/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/mcp-tool-lint.svg)](https://pypi.org/project/mcp-tool-lint/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A free, zero-config GitHub Action that lints your [Model Context Protocol](https://modelcontextprotocol.io/) (MCP) server's tool definitions in CI. It catches broken JSON Schema, prompt-injection text hidden in tool descriptions, missing safety annotations, and tool lists that waste tokens, and writes a SARIF report for GitHub Code Scanning.

It installs [`mcp-tool-lint`](https://pypi.org/project/mcp-tool-lint/) from PyPI (pinned to `1.0.0` by default) into a private virtual environment and runs it. Nothing is downloaded with `curl | bash`, and the action needs no secrets or tokens.

- Free browser version, no install: **<https://tidybytetools.com/tools/mcp-lint/>**
- CLI on PyPI: **<https://pypi.org/project/mcp-tool-lint/>**
- CLI source and rule reference: **<https://github.com/tidybytetools/mcp-tool-lint>**

## Quick start

Save your server's `tools/list` response (or just `{"tools": [...]}`) to a file in your repo, for example `tools.json`, then add `.github/workflows/mcp-lint.yml`:

```yaml
name: MCP lint

on:
  push:
  pull_request:

permissions:
  contents: read

jobs:
  mcp-lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: tidybytetools/mcp-tool-lint-action@v1
        with:
          path: tools.json
```

The check fails if any tool has an error. Warnings are reported but do not fail the build unless you set `fail-on-warnings: true`.

## GitHub Code Scanning (SARIF)

The action always writes a SARIF 2.1.0 file (default `mcp-tool-lint.sarif`, or set `sarif-file`). Upload it so findings show up in the repository's **Security** tab and as annotations on pull requests:

```yaml
name: MCP lint

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read
  security-events: write

jobs:
  mcp-lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: tidybytetools/mcp-tool-lint-action@v1
        id: mcp-lint
        continue-on-error: true
        with:
          path: tools.json
          sarif-file: mcp-tool-lint.sarif
      - uses: github/codeql-action/upload-sarif@v3
        if: always() && steps.mcp-lint.outputs.sarif-file != ''
        with:
          sarif_file: ${{ steps.mcp-lint.outputs.sarif-file }}
          category: mcp-tool-lint
      - name: Fail if MCP tools have errors
        if: steps.mcp-lint.outcome == 'failure'
        run: exit 1
```

`continue-on-error: true` lets the SARIF upload run even when linting finds errors; the last step then fails the job.

## Inputs

| Input | Default | Description |
|---|---|---|
| `path` | *(required)* | Path to a JSON file with MCP tool definitions: a `tools/list` response, `{"tools": [...]}`, or a tools array. |
| `budget` | `4000` | Token budget for all tools together (CLI `--token-budget`). Going over it is a warning. |
| `tool-budget` | `600` | Token budget for a single tool (CLI `--tool-token-budget`). |
| `format` | `text` | Format printed to the job log: `text`, `json`, or `sarif`. The SARIF file is written either way. |
| `sarif-file` | `mcp-tool-lint.sarif` | Where to write the SARIF 2.1.0 report. Parent folders are created if needed. |
| `fail-on-warnings` | `false` | Set to `true` to fail on warnings too (CLI `--strict`). Errors always fail. |
| `fail-under` | *(empty)* | Optional minimum score from 0 to 100. The check fails if the score is below it (CLI `--fail-under`). |
| `version` | `1.0.0` | Version of `mcp-tool-lint` to install from PyPI. |

## Outputs

| Output | Description |
|---|---|
| `score` | Lint score from 0 to 100. |
| `errors` | Number of errors found. |
| `warnings` | Number of warnings found. |
| `tokens` | Estimated tokens used by all tool definitions together. |
| `sarif-file` | Path to the SARIF report that was written. |

Outputs are set even when the check fails because of lint errors, so later steps can read them.

```yaml
      - uses: tidybytetools/mcp-tool-lint-action@v1
        id: lint
        with:
          path: tools.json
          budget: 3000
          fail-on-warnings: true
      - run: echo "Score ${{ steps.lint.outputs.score }}/100, ${{ steps.lint.outputs.errors }} errors, ${{ steps.lint.outputs.tokens }} tokens"
```

## Examples

This repo ships two fixtures:

- [`examples/good-tools.json`](examples/good-tools.json): clean tools, score 100, exit 0.
- [`examples/bad-tools.json`](examples/bad-tools.json): duplicate and invalid names, a missing name, invalid schema types, prompt-injection text, and deep nesting. It exits 1.

The [`CI workflow`](.github/workflows/ci.yml) runs `uses: ./` against both on Ubuntu, Windows, and macOS on every push.

## Try it locally

```bash
pip install mcp-tool-lint
mcp-tool-lint tools.json
mcp-tool-lint tools.json --format sarif > mcp-tool-lint.sarif
```

Or without installing: `uvx mcp-tool-lint tools.json`.

## Requirements

Python 3.10 or newer on the runner. GitHub-hosted Ubuntu, Windows, and macOS runners already include it. On a custom runner, add `actions/setup-python` before this action.

## License

[MIT](LICENSE) © Tidy Byte Tools
