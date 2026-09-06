"""Native notification sounds for Windows and macOS."""

import subprocess
import sys


def play_notification() -> None:
    """Play a notification sound, waiting until playback finishes.

    Use the SystemAsterisk sound on Windows and Glass on macOS.
    Playback respects the system volume and sound configuration.

    Parameters
    ----------
    None

    Returns
    -------
    None
        This function only plays a sound.

    Raises
    ------
    NotImplementedError
        If the platform is neither Windows nor macOS.
    RuntimeError
        If Windows cannot play the sound.
    OSError
        If the macOS sound player cannot be started.
    subprocess.CalledProcessError
        If the macOS sound player fails.
    """
    if sys.platform == "win32":
        import winsound

        winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS)
    elif sys.platform == "darwin":
        subprocess.run(
            ["/usr/bin/afplay", "/System/Library/Sounds/Glass.aiff"], check=True
        )
    else:
        raise NotImplementedError(
            f"Notification sounds are unsupported on {sys.platform}"
        )
