#!/usr/bin/env python3
# -*- coding: utf-8 -*-


import sys
import unittest
import multiprocessing


def show_rainbow():
    from control.adapter.real_matrix import RealMatrix
    from control.effects.rainbow_wave import RainbowWave
    from tests import run_demo

    run_demo(RealMatrix, RainbowWave)


def display_process():
    worker = multiprocessing.Process(target=show_rainbow)
    worker.start()
    worker.join()
    sys.exit(worker.exitcode)


@unittest.skipUnless(__name__ == "__main__", "Manual Raspberry Pi display check")
class TestRealMatrix(unittest.TestCase):
    def test_rgb_matrix(self):
        p = multiprocessing.Process(target=display_process)
        p.start()
        p.join()
        self.assertEqual(p.exitcode, 0)


if __name__ == "__main__":
    try:
        unittest.main()
    except KeyboardInterrupt:
        sys.exit(0)
