#!/usr/bin/env python3
# -*- coding: utf-8 -*-


import unittest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch


class TestWeather(unittest.TestCase):
    def test_refresh_before_rendering_a_stale_forecast(self):
        from tests.offline import stop_after, weather

        matrix = Mock()
        now = datetime.now()
        current = {
            "time": [now],
            "temperature_2m_max": [12, 13, 14, 15],
            "temperature_2m_min": [-2, 0, 1, 2],
            "precipitation_probability": [90, 70, 50, 30],
            "icons": ["rain", "snow", "cloudy", "sunny"],
        }
        with patch.object(weather, "WeatherBinding") as binding, patch.object(weather, "time"):
            stale = dict(current, time=[now - timedelta(days=1)], temperature_2m_max=[0] * 4)
            binding.return_value.get.side_effect = [stale, current]
            options = Mock()
            options.get_brightness.return_value = 0.5
            weather.Weather.run(Mock(return_value=matrix), options, stop_after(1))
            self.assertEqual(binding.return_value.get.call_count, 2)

        matrix.SwapOnVSync.assert_called_once_with(matrix.CreateFrameCanvas.return_value)
        text = {call.args[2:4]: call.args[-1] for call in matrix.graphics.DrawText.call_args_list}
        self.assertEqual((text[15, 21], text[37, 21], text[54, 21]), ("12", "-2", "90"))
        for row, icon in enumerate(current["icons"]):
            matrix.SetImageFromFile.assert_any_call(icon, 2, 15 + row * 12, 0.5)


if __name__ == "__main__":
    from control.adapter.emulated_matrix import EmulatedMatrix
    from control.effects.weather import Weather
    from tests import run_demo

    run_demo(EmulatedMatrix, Weather)
