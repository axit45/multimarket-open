# MultiMarket Open

MultiMarket Open is the public, read-only toolkit extracted from the MultiMarket Desktop project. It helps developers inspect marketplace data saved locally, normalize observations across venues, reject stale records, and produce reproducible descriptive statistics.

The project is an initial public release (v0.1.0). It is not a claim of widespread adoption, financial performance, or official affiliation with any marketplace.

## Features

- Offline parsing of saved Fragment listing/sale HTML, Bubble rarity HTML, and YGift rarity JSON snapshots, adapted from the existing desktop project's parsers.
- A common JSON schema for observations, explicit currency, identity, and timestamp validation.
- Latest-record deduplication by collection, venue, currency, and serial; separate analysis of asking prices and completed sales.
- Per-group sample counts, median completed-sale price when the minimum sample is met, and lowest fresh observed ask.
- No account connection, credential storage, network requests, automated purchase, order placement, or listing.
- Standard-library Python; an optional Tkinter desktop viewer, deterministic synthetic fixtures and automated tests.

## Quick start

Python 3.10+ is required. From the repository directory, no installation is needed:

```bash
python -m multimarket_open analyze examples/observations.json --as-of 2026-12-31T12:15:00Z
python -m multimarket_open parse-fragment examples/fragment.html --collection democalendar --as-of 2026-12-31T12:15:00Z
python -m multimarket_open parse-bubble-rarity examples/bubble-rarity.html
python -m unittest discover -s tests -v
```

For a desktop viewer, run `python -m multimarket_open.desktop` (requires Python with Tkinter). Open the sample JSON and set the snapshot time to `2026-12-31T12:15:00Z`. The table and JSON export are read-only analysis outputs.

All examples are synthetic; their price values are not real market quotes.

## Input format

The analysis command reads a JSON array with these fields:

| Field | Type |
| --- | --- |
| collection, market, model, backdrop, symbol | nonempty strings |
| serial | positive integer |
| kind | `sale` or `ask` |
| price | positive decimal string |
| currency | explicit currency code |
| at | timezone-aware ISO timestamp or positive Unix timestamp |

It groups by collection, market, traits and currency. Historical sales and recent asks are treated differently; adjust `--days`, `--max-ask-age` and `--min-sample` as appropriate. Observations outside the chosen window and malformed records are reported as rejected. The supplied snapshot collection time must be accurate: the parsers cannot prove that a saved price is currently available.

## Scope and contributing

This public release deliberately excludes the private desktop application's automated transaction modules, account integrations and configuration, internal strategies, and embedded historical data. Existing marketplace parsers can break when source formats change; please report parsing bugs with a **synthetic or redacted** reproducible fixture. Contributions improving adapters, error handling, validation, tests and documentation are welcome.

Only use data you were authorized to access, respecting source terms and licenses. No real-time feeds are bundled.

## License

MIT. This repository is independently maintained and is not affiliated with any referenced marketplace. The toolkit produces descriptive data, not financial advice or executable orders.
