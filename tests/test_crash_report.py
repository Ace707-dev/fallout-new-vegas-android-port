import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from crash_report import Symbols, report


class CrashReportTest(unittest.TestCase):
    def test_caller_lr_and_duplicate(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp)
            (p / "build").mkdir()
            unit = {"source": "example.cpp", "functions": [
                {"address": "0x00401000", "symbol": "?Caller@@YAXXZ"}]}
            (p / "build/units.json").write_text(json.dumps(
                {"note": "1.4.0.525", "units": [unit]}))
            (p / "example.cpp").write_text(
                "// @fnv 0x00401000\n// pdb: Uncertain | example.obj | retail, low\n")
            trace = """CRASH: signal 11 code 2 at address 0x7400000011 (thread 2)
  sp 123
  guest mem base 0x7400000000
  #-1 libmain.so+0x888
  #-2 libmain.so+0x555 (f_409999+0x20)
  #03 libmain.so+0x888
  #04 libmain.so+0x999 (f_401000+0x14)
"""
            a, b = p / "a.log", p / "b.log"
            a.write_bytes(trace.encode())
            b.write_bytes((trace + trace.replace("thread 2", "thread 3")).replace("\n", "\r\n").encode())
            report([a, b], Symbols(p), p / "out")
            rows = json.loads((p / "out/crashes.json").read_text(encoding="utf-8"))
            self.assertEqual(len(rows), 2)
            self.assertEqual(len(rows[0]["copies"]), 1)
            self.assertEqual(rows[0]["group"], "f_401000")
            self.assertEqual(rows[0]["origin"]["number"], 3)
            self.assertEqual(rows[0]["guest_fault"], "0x11")
            self.assertEqual(rows[0]["first_guest"]["resolved"]["name"], "Caller")
            self.assertEqual(rows[0]["first_guest"]["resolved"]["line"], 1)


if __name__ == "__main__":
    unittest.main()
