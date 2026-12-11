"""Regression checks for label rejection and active application selection."""
import sys
import tempfile
import unittest
from pathlib import Path
from prepare_training_dataset import parse_boxes

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model_web_app import find_latest_best_pt


class PreparationTests(unittest.TestCase):
    def test_labels(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'label.txt'
            path.write_text('0 0.5 0.5 0.2 0.2')
            self.assertEqual(len(parse_boxes(path)),1)
            for text in ('0 nan 0.5 0.2 0.2','0 0.1 0.5 0.5 0.2',
                         '0 0.5 0.5 0 0.2','1 0.5 0.5 0.2 0.2'):
                with self.subTest(text=text):
                    path.write_text(text)
                    with self.assertRaises(ValueError):
                        parse_boxes(path)
            path.write_text('')
            self.assertEqual(parse_boxes(path),[])

    def test_pinned_trained_model(self):
        path=find_latest_best_pt()
        self.assertTrue(path.is_file())
        self.assertIn('runs',path.parts)
        self.assertEqual(path.name, 'best.pt')


if __name__=='__main__':
    unittest.main()
