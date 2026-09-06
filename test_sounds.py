"""Notification sound checks without audible playback."""

import subprocess
from unittest.mock import Mock, patch

from fio import play_notification


def test_play_notification() -> None:
    """Check native dispatch and propagate playback failures.

    Parameters
    ----------
    None

    Returns
    -------
    None
        This function only makes assertions.
    """
    import fio

    assert "play_notification" in fio.__all__
    winsound = Mock(SND_ALIAS=65536)
    with (
        patch("fio.sounds.sys.platform", "win32"),
        patch.dict("sys.modules", {"winsound": winsound}),
    ):
        play_notification()
    winsound.PlaySound.assert_called_once_with("SystemAsterisk", winsound.SND_ALIAS)

    with (
        patch("fio.sounds.sys.platform", "darwin"),
        patch("fio.sounds.subprocess.run") as run,
    ):
        play_notification()
        run.assert_called_once_with(
            ["/usr/bin/afplay", "/System/Library/Sounds/Glass.aiff"], check=True
        )
        run.side_effect = subprocess.CalledProcessError(1, "afplay")
        try:
            play_notification()
        except subprocess.CalledProcessError:
            pass
        else:
            raise AssertionError("Playback failures must propagate")

    with patch("fio.sounds.sys.platform", "linux"):
        try:
            play_notification()
        except NotImplementedError:
            pass
        else:
            raise AssertionError("Unsupported platforms must raise")
