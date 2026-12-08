import tempfile
import unittest
from pathlib import Path
from endpoint_audit import load_inventory, reconcile, main
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'inventory.csv'

    def load(self, contents):
        self.path.write_text(contents, encoding='utf-8')
        return load_inventory(self.path)

    def test_normalization(self):
        rows, issues = self.load('asset_tag,serial_number,status\n a1 , s1 , DEPLOYED\n')
        self.assertEqual(rows, {'A1': {'serial_number': 'S1', 'status': 'deployed'}})
        self.assertEqual(issues, [])

    def test_duplicates(self):
        _, issues = self.load('asset_tag,serial_number,status\nA,S1,deployed\nA,S2,in_stock\nB,S1,in_stock\n')
        self.assertEqual([i['issue'] for i in issues], ['duplicate_asset_tag', 'duplicate_serial'])

    def test_invalid_fields(self):
        _, issues = self.load('asset_tag,serial_number,status\n,S1,deployed\nB,S2,unknown\nC,S3\n')
        self.assertEqual([i['issue'] for i in issues], ['missing_identifier', 'invalid_status', 'malformed_row'])

    def test_missing_header(self):
        with self.assertRaises(ValueError):
            self.load('asset_tag,status\nA,deployed\n')

    def test_reconcile(self):
        old = {'A': {'status': 'deployed'}, 'B': {'status': 'in_stock'}}
        new = {'A': {'status': 'retired'}, 'C': {'status': 'in_stock'}}
        result = reconcile(old, new)
        self.assertEqual(result['added'], ['C'])
        self.assertEqual(result['removed'], ['B'])
        self.assertEqual(result['changed'][0]['asset_tag'], 'A')

    def test_cli_exit_codes(self):
        self.load('asset_tag,serial_number,status\nA,S1,deployed\n')
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(main([str(self.path)]), 0)
            self.load('asset_tag,serial_number,status\nA,S1,unknown\n')
            self.assertEqual(main([str(self.path)]), 1)
            self.assertEqual(main([str(self.path) + '.missing']), 2)


if __name__ == '__main__':
    unittest.main()
