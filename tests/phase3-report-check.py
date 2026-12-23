import csv
import runpy
import sqlite3
import tempfile
import unittest
from pathlib import Path

app=runpy.run_path(str(Path(__file__).resolve().parents[1]/'tools/phase3-report.py'))
parse=app['v2']['parse']
sample="""W 77 1 T 9 10000000000 6000000000 40000000 6 0 100 1 354 2130000 1826000 2
L 9 0062C250 1200 10 3000
L 10 0062C250 600 5 1500
L 9 00A7F3F0 100 1 40
E 77 1
W 77 2 T 9 10000000000 6000000000 40000000 0 0 100 1 354 2130000 1826000 2
E 77 2
"""


class LightChecks(unittest.TestCase):
    def test_sparse(self):
        rows,skipped=parse(sample,light=True)
        self.assertEqual((len(rows),skipped),(2,0))
        self.assertTrue(parse(sample)[1])
        self.assertTrue(parse(sample.replace("1200 10","1 10"),light=True)[1])
        self.assertEqual(len(parse(sample[:-3],light=True)[0]),1)

    def test_join(self):
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('create table functions(addr,hex,name)')
        db.execute("insert into functions values(0x62c250,'0062C250','transform'),(0xa7f3f0,'00A7F3F0','merge')")
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            cache=p/'cache-experiment.log'
            cache.write_text('FNVCache: session=77 mode=T window=1 t_native=1234 t_checks=12 t_fallback=1 t_disabled=0\n')
            app['summarize'](parse(sample,light=True)[0],app['read_cache'](cache),db,p)
            with (p/'inclusive.csv').open(encoding='utf-8-sig') as f:
                rows={r['name']:r for r in csv.DictReader(f) if r['group']=='todos'}
            self.assertEqual(float(rows['transform']['calls_frame']),300)
            self.assertEqual(float(rows['transform']['estimated_ms_frame']),0.06)
            self.assertEqual(rows['merge']['estimated_ms_frame'],'')
            self.assertIn('1234 nativas',(p/'report.md').read_text(encoding='utf8'))


if __name__=='__main__':
    unittest.main()
