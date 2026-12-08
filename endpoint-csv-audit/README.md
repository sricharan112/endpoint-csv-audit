# Endpoint CSV Audit

A small, dependency-free Python command-line tool for validating and comparing endpoint inventory CSV exports. Designed for IT support teams and lab administrators who need to detect inventory inconsistencies without uploading device records to a third-party service.

## Features

- Detect duplicate asset tags and serial numbers, incomplete rows and invalid lifecycle statuses.
- Normalize identifiers and status values for consistent comparisons.
- Compare two snapshots to identify added, removed and changed assets.
- Produce machine-readable JSON and meaningful exit codes for automation.
- Operates locally and never modifies source CSV files.

## Quick start

Requires Python 3.10 or newer. No external packages needed.

```sh
python endpoint_audit.py sample_inventory.csv
python endpoint_audit.py sample_inventory.csv --previous sample_previous.csv
python -m unittest discover -s tests -v
```

On some systems use `python3` instead of `python`.

### Input format

```csv
asset_tag,serial_number,status
DEMO-001,SYNTHETIC001,deployed
```

Accepted status values: `in_stock`, `deployed`, `in_repair`, `retired`, `in_transit`. Extra columns are ignored. The sample records are fictional. Exit codes: 0 = no validation issues, 1 = validation issues, 2 = unreadable input or invalid schema. When comparing snapshots with duplicate tags, the first occurrence is retained; resolve validation issues before relying on comparison results.

## Project status

Initial prototype. No adoption or production use is claimed. Planned improvements include configurable column mapping, configurable status aliases, CSV report export, and larger test fixtures.

## Privacy

Use synthetic or authorized data. Reports contain asset identifiers and may contain sensitive operational information; do not publish real inventory or employer data.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under the MIT license.
