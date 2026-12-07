import os
import tempfile
import unittest

from twinfiles.core import find_duplicates, wasted_bytes
from twinfiles.cli import main


def write(d, name, data):
    path = os.path.join(d, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return path


class Tests(unittest.TestCase):
    def test_finds_duplicates_across_folders(self):
        with tempfile.TemporaryDirectory() as d:
            a = write(d, "a/x.txt", b"hello")
            b = write(d, "b/y.txt", b"hello")
            write(d, "c/z.txt", b"world")
            g = find_duplicates([d])
            self.assertEqual(len(g), 1)
            self.assertEqual(g[0]["files"], sorted([a, b]))
            self.assertEqual(wasted_bytes(g), 5)

    def test_same_size_different_content(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "a", b"abcde")
            write(d, "b", b"abcdf")
            self.assertEqual(find_duplicates([d]), [])

    def test_differs_only_after_head(self):
        with tempfile.TemporaryDirectory() as d:
            big = b"x" * 70000
            write(d, "a", big + b"1")
            write(d, "b", big + b"2")
            self.assertEqual(find_duplicates([d]), [])

    def test_exclude_and_min_size(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "a.tmp", b"same")
            write(d, "b.tmp", b"same")
            write(d, "c.txt", b"same")
            write(d, "d.txt", b"same")
            g = find_duplicates([d], excludes=["*.tmp"])
            self.assertEqual(len(g[0]["files"]), 2)
            self.assertEqual(find_duplicates([d], min_size=100), [])

    def test_hard_link_not_counted(self):
        with tempfile.TemporaryDirectory() as d:
            a = write(d, "a", b"data")
            os.link(a, os.path.join(d, "b"))
            self.assertEqual(find_duplicates([d]), [])

    def test_move_to_keeps_first_and_never_deletes(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as out:
            a = write(d, "a", b"same")
            b = write(d, "b", b"same")
            self.assertEqual(main([d, "--move-to", out]), 0)
            self.assertTrue(os.path.exists(a))
            self.assertFalse(os.path.exists(b))
            self.assertEqual(os.listdir(out), ["b"])


if __name__ == "__main__":
    unittest.main()
