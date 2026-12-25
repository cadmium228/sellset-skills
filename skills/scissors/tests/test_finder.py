import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'scripts'))
from bank import cache_path, catalog
from finder import ranked


class FinderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.old_cache = os.environ.get('SCISSORS_CACHE')
        os.environ['SCISSORS_CACHE'] = cls.temp.name
        cls.addClassCleanup(cls.restore_cache)
        cls.addClassCleanup(cls.temp.cleanup)
        cls.bank = catalog()

    @classmethod
    def restore_cache(cls):
        if cls.old_cache is None:
            os.environ.pop('SCISSORS_CACHE', None)
        else:
            os.environ['SCISSORS_CACHE'] = cls.old_cache

    def search(self, query, **options):
        args = dict(query=query, strict=False, seconds=None, recorded=False,
                    bank=None, limit=5, details=False, voice=False)
        return ranked(self.bank, SimpleNamespace(**(args | options)))

    def test_ru_en_and_inflections(self):
        for expected, queries in [
            ('wyz:click-button-soft', ['мягкий щелчок кнопки', 'мягких щелчков кнопок', 'soft button clicks']),
            ('fs:168258', ['шаги по дереву', 'шагов по дереву', 'footsteps on wood']),
            ('fs:398897', ['шелест бумаги', 'шуршание бумагой', 'paper rustling']),
            ('fs:404477', ['glass clink', 'clinking glasses', 'звон стекла']),
        ]:
            for query in queries:
                with self.subTest(query=query):
                    self.assertEqual(self.search(query, strict=True)[0]['id'], expected)

    def test_direction(self):
        self.assertEqual(self.search('короткий пролёт')[0]['id'], 'wyz:whoosh-fast-soft')
        for q in ('короткий пролёт без реверса', 'short whoosh without reverse', 'short whoosh -reverse'):
            rows = self.search(q, strict=True, limit=100)
            self.assertEqual(rows[0]['id'], 'wyz:whoosh-fast-soft')
            self.assertFalse(any('reverse' in r['id'] or r['missing'] for r in rows))
        for q in ('короткого обратного пролёта', 'reverse whoosh short'):
            rows = self.search(q, limit=100)
            self.assertEqual(rows[0]['id'], 'wyz:reverse-whoosh-short-soft')
            self.assertTrue(all('reverse' in r['id'] for r in rows))

    def test_no_incidental_matches(self):
        for q in ('мягкий', 'fast soft', 'тихий звук марсианина', 'глухой непонятный звук', 'без реверса'):
            self.assertEqual(self.search(q), [], q)
        self.assertFalse(any('tone-step' in r['id'] for r in self.search('шаги', limit=100)))
        self.assertEqual({r['id'] for r in self.search('шаги по дереву')}, {'fs:168258', 'plink:step-wood'})

    def test_missing_timbre(self):
        q = 'глухой удар по дереву'
        rows = self.search(q, recorded=True, limit=2)
        self.assertEqual({r['id'] for r in rows}, {'fs:406270', 'fs:406271'})
        self.assertEqual(rows[0]['missing'], ['thud'])
        self.assertEqual(self.search(q, recorded=True, strict=True), [])

    def test_provenance(self):
        self.assertEqual(self.search('шелест бумаги', recorded=True, strict=True)[0]['id'], 'fs:398897')
        self.assertEqual(self.search('whoosh', bank='bart', recorded=True), [])
        self.assertEqual(self.search('шаги', bank='plink', recorded=True), [])
        self.assertEqual(self.search('шаги по дереву', bank='plink')[0]['takes'], 4)

    def test_voice(self):
        for q, first, under_speech in [('impact firm', 'impact-deep-firm', 'impact-light-firm'),
                                       ('whoosh hard', 'whoosh-fast-hard', 'whoosh-slow-hard')]:
            self.assertEqual(self.search(q, bank='wyz', strict=True)[0]['id'], 'wyz:' + first)
            self.assertEqual(self.search(q, bank='wyz', strict=True, voice=True)[0]['id'], 'wyz:' + under_speech)

    def test_duration(self):
        self.assertEqual(self.search('шаги по дереву', seconds=0.22)[0]['id'], 'plink:step-wood')
        self.assertEqual(self.search('whoosh', bank='wyz', seconds=0.99)[0]['id'], 'wyz:whoosh-slow-soft')

    def test_preview_and_details(self):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            rows = self.search('мягкий щелчок', voice=True, limit=3)
            self.assertEqual(self.search('неведомый'), [])
        self.assertEqual(output.getvalue(), '')
        self.assertEqual(len(rows), 3)
        self.assertEqual(set(rows[0]), set('id title seconds takes local origin sync missing'.split()))
        row = self.search('whoosh fast soft', seconds=0.25, details=True, strict=True)[0]
        self.assertEqual(row['id'], 'wyz:whoosh-fast-soft')
        self.assertEqual(row['seconds'], 0.25)
        self.assertEqual(row['takes'], 1)
        for field in ('sync', 'use', 'avoid', 'fits', 'voice_db'):
            self.assertEqual(row[field], self.bank[row['id']][field])

    def test_extended_index(self):
        self.bank = catalog(online=True)
        rows = self.search('camera shutter', bank='fs', strict=True, limit=100, details=True)
        self.assertTrue(rows)
        self.assertTrue(all(not r['local'] for r in rows))
        self.assertFalse(any('range' in r for r in rows))
        recorded = self.search('camera shutter', bank='fs', strict=True, recorded=True)
        self.assertEqual([r['id'] for r in recorded], ['fs:213180'])
        self.assertFalse(recorded[0]['local'])
        sha = self.bank['fs:213180']['takes'][0]['sha256']
        path = cache_path(sha)
        path.parent.mkdir(parents=True)
        path.write_bytes(b'cached')
        try:
            self.assertTrue(self.search('camera shutter', bank='fs', strict=True, recorded=True)[0]['local'])
        finally:
            path.unlink()


if __name__ == '__main__':
    unittest.main()
