# Copyright FuseSoC contributors
# Licensed under the 2-Clause BSD License, see LICENSE for details.
# SPDX-License-Identifier: BSD-2-Clause

import itertools
import os
import unittest
from pathlib import Path

from fusesoc.utils import unique_dirs


class UniqueDirsTests(unittest.TestCase):
    def test_permutations_preserve_first_seen_dir_order(self):
        for order in itertools.permutations(("first", "second", "third", "fourth")):
            with self.subTest(order=order):
                files = [os.path.join(d, "header.h") for d in order]
                files += [
                    os.path.join(order[0], "next.h"),
                    os.path.join(order[-1], "last.h"),
                ]
                self.assertEqual(unique_dirs(files), list(order))

    def test_repeated_and_bare_names(self):
        files = [
            "bare.h",
            os.path.join("a", "x.h"),
            "another.h",
            os.path.join("b", "y.h"),
        ]
        self.assertEqual(unique_dirs(files), ["", "a", "b"])

    def test_generator_and_pathlike(self):
        files = (Path("sub") / x for x in ("one", "two"))
        self.assertEqual(unique_dirs(files), ["sub"])

    def test_empty(self):
        self.assertEqual(unique_dirs([]), [])

    def test_single_directory(self):
        self.assertEqual(unique_dirs(["a/header.h", "a/next.h"]), ["a"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
