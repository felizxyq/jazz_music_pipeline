import sqlite3
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from server import byte_range, catalog, record, history, export


class TestStudio(unittest.TestCase):
    def test_catalog_without_media(self):
        with tempfile.TemporaryDirectory() as root:
            rows, paths = catalog(Path(root))
            self.assertEqual(len(rows), 14)
            self.assertFalse(paths)
            self.assertIsNone(rows[0]['prompt'])
            self.assertEqual(rows[0]['ref']['start_sec'], 35)
            self.assertEqual(sum(bool(r['model']) for r in rows), 13)

    def test_range(self):
        self.assertEqual(byte_range(None, 10), (0, 9))
        self.assertEqual(byte_range('bytes=2-11', 10), (2, 9))
        self.assertEqual(byte_range('bytes=-3', 10), (7, 9))
        self.assertEqual(byte_range('bytes=2-', 10), (2, 9))
        for bad in ('bytes=10-', 'bytes=-0', 'bytes=4-2', 'bytes=0-1,4-5'):
            self.assertRaises(ValueError, byte_range, bad, 10)

    def test_resume(self):
        rows = [dict(n=2, ms=1000, hash='abc')]
        clip = dict(kind='clip', n=2, a=0, b=1000, quote='原话', uses=[])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'test.db'
            with closing(sqlite3.connect(path)) as db, db:
                db.execute('create table events(id integer primary key,body text,stamp text default current_timestamp)')
                for a,b in [(-1,2),(4,4),(2,1001)]:
                    self.assertRaises(ValueError,record,db,rows,dict(clip,a=a,b=b))
                note = dict(kind='clip', n=2, quote='0:35 贝斯', uses=[])
                self.assertRaises(ValueError, record, db, rows, dict(note, a=10))
                record(db, rows, note)
                parent = record(db,rows,clip)
                for change in ['A','B']:
                    record(db,rows,dict(kind='draft',parent=parent,change=change))
                record(db,rows,dict(kind='withdraw',parent=parent))
            with closing(sqlite3.connect(path)) as db:
                events = history(db)
                self.assertEqual(len(events),5)
                self.assertEqual([e['change'] for e in events[2:4]],['A','B'])
                for term in ('原话','撤回判断','来源 #2','整曲','0:35 贝斯','0–1000 ms'):
                    self.assertIn(term,export(events))

    def test_library_is_read_only_and_scoped(self):
        import json
        from taste import library
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            self.assertEqual(library(root)[1], {})
            for folder in ('cases','lab','jazz/exp005_seed15'):
                (root/folder).mkdir(parents=True)
            sample = 'jazz/exp005_seed15/P4_jazz_hop_flute_piano.mp3'
            (root/sample).touch()
            (root/'other.mp3').touch()
            catalog = root/'cases/prompts_catalog.json'
            catalog.write_text(json.dumps({'channels':{'A':{'tracks':[
                {'id':'P4','audio':sample},{'id':'P2','audio':'other.mp3'}]}}}))
            checklist = root/'lab/coverage-checklist.md'
            checklist.write_text('| L09 | flute | woodwind | 未探索 | | test |')
            data, paths = library(root)
            self.assertEqual(list(paths), ['P4'])
            self.assertNotIn('audio', data['tracks'][0])
            self.assertIn('待确认', data['coverage'][0]['status'])
            self.assertIn('未探索', checklist.read_text())

    def test_pair_choice(self):
        from server import preference
        with closing(sqlite3.connect(':memory:')) as db:
            self.assertIsNone(preference(db,'pair'))
            for choice in ('A','B','both','neither'):
                self.assertEqual(preference(db,'pair',choice),choice)
            self.assertIsNone(preference(db,'other'))
            self.assertRaises(ValueError,preference,db,'pair','invalid')
            self.assertEqual(preference(db,'pair'),'neither')
            self.assertEqual(db.execute('select count(*) from comparisons').fetchone()[0],4)

    def test_three_way_choice(self):
        from server import preference
        with closing(sqlite3.connect(':memory:')) as db:
            preference(db,'p5-01:test','A')
            self.assertEqual(preference(db,'palm-01:test','C'),'C')
            self.assertEqual(preference(db,'p5-01:test'),'A')
            self.assertRaises(ValueError,preference,db,'p5-01:test','C')
