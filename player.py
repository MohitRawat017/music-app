import os
import sys
import time

# Add VLC's installation folder to DLL search path on Windows when present
if sys.platform.startswith("win"):
    vlc_path = r"C:\Program Files\VideoLan\VLC"
    if os.path.isdir(vlc_path):
        os.add_dll_directory(vlc_path)

import vlc


class simplePlayer:
    """Thin wrapper around python-vlc for audio stream playback."""

    def __init__(self):
        """Create a VLC instance and media player."""
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()  # type: ignore
        self._current_media = None

    def play(self, media_url: str) -> bool:
        """Start playback of a media URL; return False if URL is missing."""
        if not media_url or not isinstance(media_url, str) or not media_url.strip():
            return False
        media = self.instance.media_new(media_url.strip())  # type: ignore
        if media is None:
            return False
        self.player.set_media(media)
        self.player.play()
        self._current_media = media
        time.sleep(0.3)
        return True

    def pause(self) -> None:
        """Toggle pause on the player."""
        self.player.pause()

    def stop(self) -> None:
        """Stop playback and reset current media state."""
        try:
            self.player.stop()
        finally:
            self._current_media = None

    def set_volume(self, volume: int) -> None:
        """Clamp and apply playback volume between 0 and 100."""
        vol = max(0, min(100, int(volume)))
        self.player.audio_set_volume(vol)

    def get_state(self) -> str:
        """Return the current VLC player state string."""
        state = self.player.get_state()
        return str(state)
