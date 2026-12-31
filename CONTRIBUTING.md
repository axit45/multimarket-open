# Contributing to MultiMarket Open

Thank you for helping improve this offline marketplace-data toolkit.

## Getting started

1. Fork and clone the repository.
2. Run `python -m unittest discover -s tests -v` from the repository root.
3. Create a focused branch, add or revise a synthetic fixture when appropriate, and run tests again.
4. Open a pull request explaining the change and any limitations.

## Useful contributions

- New snapshot adapters with deterministic, redacted or synthetic fixtures.
- Stronger schema and timestamp validation.
- Error handling and clear documentation.
- Tests for regressions and platform compatibility.

## Scope

Keep the public toolkit local and read-only. Do not include API credentials, private customer data, real marketplace exports containing personal information, transaction automation or code that bypasses access restrictions.

Use issue reports for non-sensitive reproducible bugs. For potential security problems, follow [SECURITY.md](SECURITY.md).
