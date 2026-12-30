import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'features'))
from a0_features import extract, delta

class FeaturesTests(unittest.TestCase):
    def test_rates(self):
        a={'monotonic_ns':0,'proc':{'stat':'cpu 10 0 0 10 0 0 0 0\nctxt 20\n','pressure/io':'some avg10=0 total=100\n'}}
        b={'monotonic_ns':2_000_000_000,'proc':{'stat':'cpu 20 0 0 20 0 0 0 0\nctxt 40\n','pressure/io':'some avg10=0 total=1000100\n'}}
        f=extract([a,b]); self.assertEqual(f['ctxt_per_s'],10); self.assertEqual(f['cpu_busy_fraction'],0.5); self.assertEqual(f['psi_io_some_fraction'],0.5); self.assertIsNone(f['psi_io_full_fraction'])
    def test_reset(self): self.assertIsNone(delta(10,1))
    def test_short(self):
        with self.assertRaises(ValueError): extract([])
    def test_timestamp(self):
        with self.assertRaises(ValueError): extract([{'monotonic_ns':1},{'monotonic_ns':1}])
