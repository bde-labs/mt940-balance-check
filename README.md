Check a saved MT940 file to see whether each opening balance plus its entries equals the closing balance.

![Checks](https://github.com/bde-labs/mt940-balance-check/actions/workflows/checks.yml/badge.svg) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-green) ![MIT](https://img.shields.io/badge/license-MIT-blue)

## Quickstart

```sh
uvx --from git+https://github.com/bde-labs/mt940-balance-check mt940-balance-check samples/clean-entry.mt940
pipx install git+https://github.com/bde-labs/mt940-balance-check
python3 -B -m mt940_balance_check samples/clean-entry.mt940
```

The clean sample prints:

```text
verdict clean
```

`python3 -B -m mt940_balance_check samples/closing-mismatch.mt940` prints:

```text
line 5 closing-mismatch stated C 90,00 computed C 100,00 difference -10,00
verdict findings 1
```

Use `--json` for machine-readable output and `--year-restart` to allow statement numbering to restart in a later year. Exit codes are 0 for clean, 1 for findings, and 2 for unreadable input.

## What it checks

| Code or unreadable reason | Source |
| --- | --- |
| unreadable argv | read gate |
| unreadable io | read gate |
| unreadable size | read gate |
| unreadable cr | read gate |
| unreadable nul | read gate |
| unreadable utf8 | read gate |
| unreadable char | read gate |
| unreadable empty | read gate |
| unreadable block | read gate |
| unreadable tags | read gate |
| missing | tags |
| duplicate | tags |
| unknown-tag | tags |
| order | tags |
| balance-extra | tags |
| line-extra | tags |
| trailing-86 | tags |
| orphan-86 | tags |
| reference-20 | field |
| reference-21 | field |
| account | field |
| statement-number | field, chain |
| sequence | field, chain |
| mark | field, entries |
| date | field, entries |
| currency | field |
| amount-limit | field, entries |
| amount-form | field, entries |
| zero-mark | field, entries |
| amount-scale | field, entries |
| funds-code | entries |
| type-code | entries |
| reference | entries |
| line-long | entries |
| entry-limit | entries |
| info-lines | information |
| info-long | information |
| balance-tag | tags, chain |
| opening-gap | chain |
| date-order | field, chain |
| closing-mismatch | equation |

## Scope and non-goals

A clean file is not a claim about a real account. The tool gives no financial advice. It does not connect to a bank, reconcile a ledger, convert formats, or interpret structured information lines.

## Contributing

Issues, fixtures, and pull requests are welcome.
