#!/usr/bin/env python3
# -*- coding: utf-8 -*-


import unittest
from unittest.mock import Mock, patch


class TestRainbowWave(unittest.TestCase):
    def test_frame_coverage_brightness_and_rotation(self):
        from tests.offline import rainbow_wave, stop_after

        matrix = Mock()
        first = matrix.CreateFrameCanvas.return_value
        second = matrix.SwapOnVSync.return_value
        options = Mock()
        options.get_brightness.side_effect = [1.0, 0.2]
        with patch.object(rainbow_wave, "time"):
            rainbow_wave.RainbowWave.run(Mock(return_value=matrix), options, stop_after(2))

        self.assertEqual(matrix.SwapOnVSync.call_count, 2)
        for canvas in (first, second):
            pixels = {call.args[:2] for call in canvas.SetPixel.call_args_list}
            self.assertEqual(pixels, {(x, y) for x in range(4) for y in range(4)})
        first.SetPixel.assert_any_call(0, 0, 255, 0, 0)
        second.SetPixel.assert_any_call(1, 0, 51, 0, 0)

    def test_stop_before_first_frame(self):
        from tests.offline import rainbow_wave, stop_after

        matrix = Mock()
        rainbow_wave.RainbowWave.run(Mock(return_value=matrix), Mock(), stop_after(0))
        matrix.SwapOnVSync.assert_not_called()


if __name__ == "__main__":
    from control.adapter.emulated_matrix import EmulatedMatrix
    from control.effects.rainbow_wave import RainbowWave
    from tests import run_demo

    run_demo(EmulatedMatrix, RainbowWave)
