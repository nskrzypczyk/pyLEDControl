"""Load just the effects under test, without local settings or hardware drivers."""
import sys
from types import SimpleNamespace
from unittest.mock import Mock, patch

settings = SimpleNamespace(
    LOG_LEVEL="WARNING",
    WEATHER_LAT=0.0,
    WEATHER_LONG=0.0,
    MATRIX_DIMENSIONS=SimpleNamespace(
        WIDTH=SimpleNamespace(value=4), HEIGHT=SimpleNamespace(value=4)
    ),
    rgb_options=lambda: None,
)

# Importing control.effects normally loads every plugin. Avoid that scan and
# the log files and shared weather cache created at module import time.
with patch.dict(sys.modules, settings=settings), patch("misc.logging.Log"), \
        patch("diskcache.Cache"), patch("pkgutil.walk_packages", return_value=[]):
    from bindings import weather_binding
    from control.effects import rainbow_wave, weather


def stop_after(frames):
    """Send the same stop signal as MatrixProcess after a bounded number of frames."""
    conn = Mock()
    conn.poll.side_effect = [False] * frames + [True]
    conn.recv.return_value = True
    return conn
