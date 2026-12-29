from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from diskcache import Cache
from tests.offline import weather_binding


class TestWeatherBinding(unittest.TestCase):
    def test_daily_aggregation_and_cache(self):
        start = datetime(2024, 1, 1)
        hourly = {
            "time": [(start + timedelta(hours=i)).timestamp() for i in range(96)],
            "temperature_2m": list(range(96)),
            "cloudcover": [0] * 24 + [40] * 24 + [85] * 24 + [100] * 24,
            "precipitation_probability": [0] * 72 + [85] * 24,
            "showers": [0] * 96,
            "snowfall": [0] * 96,
            "rain": [0] * 72 + [2] * 24,
        }
        binding = weather_binding.WeatherBinding()
        with TemporaryDirectory() as directory, Cache(directory) as cache, \
                patch.object(weather_binding.requests, "get") as get:
            binding.cache = cache
            get.return_value.json.return_value = {"hourly": hourly}
            forecast = binding.get()
            self.assertEqual(binding.get(), forecast)
            get.assert_called_once()

        self.assertEqual(forecast["time"], [start + timedelta(days=i) for i in range(4)])
        self.assertEqual(forecast["temperature_2m_min"], [0, 24, 48, 72])
        self.assertEqual(forecast["temperature_2m_max"], [23, 47, 71, 95])
        self.assertEqual(forecast["temperature_2m_avg"], [11.5, 35.5, 59.5, 83.5])
        self.assertEqual(forecast["rain"], [0, 0, 0, 2])
        self.assertEqual([Path(icon).stem for icon in forecast["icons"]],
                         ["sunny", "cloudy", "covered", "rain"])

    def test_snow_and_shower_thresholds(self):
        forecast = weather_binding._prepare_output({
            "precipitation_probability": [60, 61, 75, 75],
            "showers": [2, 2, 1, 0],
            "snowfall": [0, 0, 1, 0.5],
            "icons": [],
        })
        self.assertEqual([Path(icon).stem for icon in forecast["icons"]],
                         ["rain", "shower", "snow", "rain"])

    def test_get_all_icons(self):
        icons = weather_binding._get_all_weather_icons()
        for name in ("sunny", "rain", "cloudy", "snow", "covered", "shower"):
            with self.subTest(icon=name):
                self.assertEqual(Path(icons[name]), Path("display/weather-icons") / (name + ".png"))
                self.assertTrue(Path(icons[name]).is_file())
