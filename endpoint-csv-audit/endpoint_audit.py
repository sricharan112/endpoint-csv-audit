"""Offline endpoint inventory validation and reconciliation."""
import argparse
import csv
import json
import sys
from pathlib import Path

REQUIRED = ('asset_tag', 'serial_number', 'status')
STATUSES = {'in_stock', 'deployed', 'in_repair', 'retired', 'in_transit'}


def load_inventory(path):
    """Return normalized rows and validation issues; never modify input."""
    rows, issues = {}, []
    serials = set()
    with open(path, encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not set(REQUIRED).issubset(reader.fieldnames):
            raise ValueError('CSV must include: ' + ', '.join(REQUIRED))
        for line, row in enumerate(reader, 2):
            if None in row or any(row.get(k) is None for k in REQUIRED):
                issues.append({'line': line, 'issue': 'malformed_row'})
                continue
            tag, serial, status = ((row[k] or '').strip() for k in REQUIRED)
            tag, serial, status = tag.upper(), serial.upper(), status.lower()
            if not tag or not serial:
                issues.append({'line': line, 'issue': 'missing_identifier'})
                continue
            if status not in STATUSES:
                issues.append({'line': line, 'issue': 'invalid_status', 'asset_tag': tag})
            if tag in rows:
                issues.append({'line': line, 'issue': 'duplicate_asset_tag', 'asset_tag': tag})
                continue
            if serial in serials:
                issues.append({'line': line, 'issue': 'duplicate_serial', 'asset_tag': tag})
            serials.add(serial)
            rows[tag] = {'serial_number': serial, 'status': status}
    return rows, issues


def reconcile(before, after):
    """Compare two normalized inventory dictionaries deterministically."""
    return {
        'added': sorted(after.keys() - before.keys()),
        'removed': sorted(before.keys() - after.keys()),
        'changed': [ {'asset_tag': k, 'before': before[k], 'after': after[k]}
                     for k in sorted(before.keys() & after.keys()) if before[k] != after[k] ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path, help='Current CSV')
    parser.add_argument('--previous', type=Path, help='Previous CSV for comparison')
    args = parser.parse_args(argv)
    try:
        current, issues = load_inventory(args.inventory)
        result = {'asset_count': len(current), 'issues': issues}
        if args.previous:
            previous, previous_issues = load_inventory(args.previous)
            result['previous_issues'] = previous_issues
            result['comparison'] = reconcile(previous, current)
        print(json.dumps(result, indent=2))
        return 1 if issues or result.get('previous_issues') else 0
    except (OSError, UnicodeError, ValueError, csv.Error) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
