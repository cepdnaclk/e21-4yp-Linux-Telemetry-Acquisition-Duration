import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'collectors' / 'a0'))
from collector import capture, collect


class A0Tests(unittest.TestCase):
    def test_capture_preserves_content_and_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'stat').write_text('ctxt 42\n')
            values, errors = capture(root, ('stat', 'missing'))
            self.assertEqual(values, {'stat': 'ctxt 42\n'})
            self.assertIn('missing', errors)

    def test_invalid_rate(self):
        with self.assertRaises(ValueError):
            collect('unused.jsonl', 1, 0)

    def test_live_bounded_collection(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'sample.jsonl'
            result = collect(output, 0.4, 10)
            samples = [json.loads(line) for line in output.read_text().splitlines()]
            self.assertEqual(result['samples'], len(samples))
            self.assertGreater(len(samples), 0)
            self.assertIn('stat', samples[0]['proc'])
            self.assertIn('wall_utc', samples[0])
            self.assertEqual([s['sample_index'] for s in samples], list(range(len(samples))))
            self.assertTrue(all(a['monotonic_ns'] < b['monotonic_ns'] for a,b in zip(samples,samples[1:])))
            with self.assertRaises(FileExistsError):
                collect(output, 0.1, 10)


if __name__ == '__main__':
    unittest.main()
