import sys
from pathlib import Path
import unittest
from unittest.mock import MagicMock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import render_vertical as rv


class Vertical(unittest.TestCase):
    def setUp(self):
        self.cfg=rv.config()
        self.root=MagicMock()
        self.file=self.root.__truediv__.return_value
        self.file.exists.return_value=True
        self.file.stat.return_value.st_size=rv.SIZE

    def test_timeline(self):
        self.assertEqual(self.cfg["cuts"],[0,171,357,558,636,1065,1137])
        self.assertEqual(self.cfg["frames"],1200)
        self.assertEqual(self.cfg["dog"],[False,True,False,True,False,False,False])

    def test_cache(self):
        self.assertFalse(any(rv.missing(self.root,self.cfg,[])))

    def test_invalid_size(self):
        self.file.stat.return_value.st_size=0
        self.assertTrue(all(rv.missing(self.root,self.cfg,[])))

    def test_partial(self):
        need=rv.missing(self.root,self.cfg,[7])
        self.assertEqual([i for i,v in enumerate(need) if v],list(range(1137,1200)))

    def test_wrong_shot(self):
        with self.assertRaises(ValueError):
            rv.missing(self.root,self.cfg,[8])

