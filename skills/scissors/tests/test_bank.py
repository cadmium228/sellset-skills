"""Check that the catalogue is metadata-only and selected sounds download and cache on demand."""
import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'scripts'))
import bank


class BankTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.old_cache = os.environ.get('SCISSORS_CACHE')
        os.environ['SCISSORS_CACHE'] = cls.temp.name
        cls.addClassCleanup(cls.restore_cache)
        cls.addClassCleanup(cls.temp.cleanup)
        cls.bank = bank.catalog()

    @classmethod
    def restore_cache(cls):
        if cls.old_cache is None:
            os.environ.pop('SCISSORS_CACHE', None)
        else:
            os.environ['SCISSORS_CACHE'] = cls.old_cache

    def test_catalog_only(self):
        self.assertFalse((ROOT / 'assets' / 'cc0.zip').exists())
        self.assertFalse((ROOT / 'assets' / 'field.zip').exists())
        self.assertEqual(len(self.bank), 723)
        for key, entry in self.bank.items():
            if key.startswith('fs:'):
                self.assertIn('range', entry)
                continue
            for take in entry['takes']:
                self.assertEqual(('url' in take) + ('range' in take), 1, key)

    def test_download_then_cache(self):
        entry = self.bank['wyz:click-button-soft']
        item = entry['takes'][0]
        data = bank.get_bytes(entry, item)
        self.assertEqual(hashlib.sha256(data).hexdigest(), item['sha256'])
        with mock.patch.object(bank, 'fetch', side_effect=AssertionError('network used')), \
                mock.patch.object(bank, 'fetch_member', side_effect=AssertionError('network used')):
            self.assertEqual(bank.get_bytes(entry, item), data)

    def test_corrupt_cache_is_replaced(self):
        entry = self.bank['bart:kit-click']
        item = entry['takes'][0]
        first = bank.get_bytes(entry, item)
        path = bank.cache_path(item['sha256'])
        path.write_bytes(b'broken')
        self.assertEqual(bank.get_bytes(entry, item), first)
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), item['sha256'])

    def test_zip_member_range(self):
        entry = self.bank['plink:coin']
        for item in entry['takes']:
            data = bank.get_bytes(entry, item)
            self.assertEqual(hashlib.sha256(data).hexdigest(), item['sha256'])
            self.assertEqual(len(data), item['range'][2])


if __name__ == '__main__':
    unittest.main(verbosity=2)
