<p align="center">
  <img src="docs/banner.svg" alt="MultiMarket Open — marketplace snapshots and transparent analytics" width="100%">
</p>

<p align="center">
  <strong>Turn saved marketplace snapshots into reproducible, inspectable data.</strong>
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-28b8a6"></a>
  <a href="pyproject.toml"><img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776ab"></a>
  <a href="https://github.com/axit45/multimarket-open/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/axit45/multimarket-open/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Version 0.1.0" src="https://img.shields.io/badge/version-0.1.0-6ba6ff">
</p>

<p align="center"><a href="#quick-start">Quick start</a> · <a href="#what-it-does">Features</a> · <a href="#how-it-works">Architecture</a> · <a href="CONTRIBUTING.md">Contributing</a> · <a href="CHANGELOG.md">Project history</a></p>

## Why MultiMarket Open?

Marketplace exports are often inconsistent: identifiers, currencies, timestamps and listing statuses differ across sources. MultiMarket Open makes those differences explicit so developers can inspect data quality before calculating descriptive statistics.

Originally extracted from the MultiMarket Desktop project, this first public release is intentionally offline and read-only. It requires no API credentials or marketplace account.

## What it does

| Capability | Behavior |
|:--|:--|
| Snapshot adapters | Parse saved Fragment listing/sale HTML, Bubble rarity HTML and YGift rarity JSON |
| Validation | Require explicit currencies, positive prices, identifiers and timezone-aware timestamps |
| Data quality | Reject stale or future observations; deduplicate each serial by venue and currency |
| Descriptive analytics | Keep completed sales and asking prices separate; report counts, sale medians and lowest fresh observed asks |
| Reproducibility | Use local snapshots, explicit analysis time, synthetic examples and automated tests |
| Desktop viewer | Inspect a normalized JSON snapshot and export the resulting report using the optional Tkinter GUI |

No real-time network requests, credentials, automated trades, purchases or listings.

## Quick start

**Requirements:** Python 3.10 or later. No third-party dependencies for the CLI.

```bash
git clone https://github.com/axit45/multimarket-open.git
cd multimarket-open

python -m multimarket_open analyze examples/observations.json \
  --as-of 2026-12-31T12:15:00Z
```

The example is synthetic. The analysis reports four unique completed sales, one fresh ask and one rejected stale observation. It intentionally suppresses a sale median if the configured minimum sample is not reached.

### Parse local snapshots

```bash
python -m multimarket_open parse-fragment examples/fragment.html \
  --collection democalendar --as-of 2026-12-31T12:15:00Z

python -m multimarket_open parse-bubble-rarity examples/bubble-rarity.html
```

### Desktop viewer

```bash
python -m multimarket_open.desktop
```

Requires Python with Tkinter. Select the sample JSON and set the snapshot time to `2026-12-31T12:15:00Z`. The table and JSON export are read-only analysis outputs.

## How it works

```mermaid
flowchart LR
  A[Local HTML / JSON snapshots] --> B[Read-only adapters]
  B --> C[Normalized observations]
  C --> D[Validation & deduplication]
  D --> E[Descriptive statistics]
  E --> F[JSON report]
  E --> G[Desktop viewer]
  D --> H[Rejected records]
```

### Common observation schema

| Field | Type |
| --- | --- |
| `collection`, `market`, `model`, `backdrop`, `symbol` | Nonempty strings |
| `serial` | Positive integer |
| `kind` | `sale` or `ask` |
| `price` | Positive decimal string |
| `currency` | Explicit currency code |
| `at` | Timezone-aware ISO timestamp or positive Unix timestamp |

Historical sales and fresh asking prices are processed in separate windows. Adjust `--days`, `--max-ask-age` and `--min-sample` as appropriate. The report includes the rejection reason for malformed or out-of-window observations.

The supplied snapshot collection time must be accurate: the parsers cannot prove that a saved price is currently available.

## Repository map

```text
multimarket-open/
├── multimarket_open/
│   ├── core.py           # Offline adapters and shared utilities
│   ├── analysis.py       # Validation, normalization, statistics
│   ├── __main__.py        # CLI entry point
│   └── desktop.py         # Optional desktop viewer
├── examples/             # Synthetic, reproducible fixtures
├── tests/                # Unit tests
└── .github/workflows/    # Continuous integration
```

## Quality and development

```bash
python -m unittest discover -s tests -v
```

The initial release includes seven local unit tests covering parsing, validation, freshness, deduplication, currency separation and arithmetic. GitHub Actions is configured to run tests on Python 3.10, 3.12 and 3.14.

See [Contributing](CONTRIBUTING.md), [Security](SECURITY.md) and [Changelog](CHANGELOG.md). A small, focused issue with a synthetic or redacted example is the best way to help improve an adapter.

## Project history

MultiMarket Open is a public extraction of the existing MultiMarket Desktop project, not the full commercial application. The initial release (v0.1.0) is intended to make reusable data-processing components available under an open-source license.

Next priorities are broader format test coverage, clearer validation errors, more synthetic fixtures and improved documentation. These are plans, not features already delivered.

## Scope, privacy and license

The public release excludes private desktop transaction modules, account integrations and configuration, internal strategies and embedded historical data. Only use data you were authorized to access, respecting source terms and licenses. No real-time feeds are bundled.

**MIT licensed.** Independently maintained by [@axit45](https://github.com/axit45); no affiliation with any referenced marketplace. This toolkit provides descriptive data, not financial advice or executable orders.
