import asyncio
import importlib
import io
import json
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _make_fake_vlc():
    """Build an in-memory mock vlc module recording media player calls."""
    played_urls = []
    calls = []

    class FakeMediaPlayer:
        def __init__(self):
            self.media = None
            self.volume = 50
            self.state = "State.Stopped"

        def set_media(self, media):
            self.media = media
            calls.append(("set_media", media))

        def play(self):
            self.state = "State.Playing"
            played_urls.append(self.media)
            calls.append(("play", self.media))

        def pause(self):
            self.state = "State.Paused"
            calls.append(("pause",))

        def stop(self):
            self.state = "State.Stopped"
            calls.append(("stop",))

        def audio_set_volume(self, vol):
            self.volume = vol
            calls.append(("volume", vol))

        def get_state(self):
            return self.state

    class FakeInstance:
        def __init__(self):
            self.player = FakeMediaPlayer()

        def media_player_new(self):
            return self.player

        def media_new(self, url):
            return f"media:{url}"

    vlc_mod = types.ModuleType("vlc")
    vlc_mod.Instance = FakeInstance
    vlc_mod._played_urls = played_urls
    vlc_mod._calls = calls
    return vlc_mod


def _make_fake_yt_dlp(entries_by_query=None, raise_exc=False):
    """Build an in-memory mock yt_dlp module returning canned search results."""
    entries_by_query = entries_by_query or {}

    class FakeYoutubeDL:
        def __init__(self, opts):
            self.opts = opts

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def extract_info(self, query, download=False):
            if raise_exc:
                raise RuntimeError("network down")
            return {"entries": entries_by_query.get(query, [])}

    yt_dlp_mod = types.ModuleType("yt_dlp")
    yt_dlp_mod.YoutubeDL = FakeYoutubeDL
    return yt_dlp_mod


class PlaylistManagerTests(unittest.TestCase):
    def setUp(self):
        from playlist import PlaylistManager

        self.PlaylistManager = PlaylistManager
        self.tmpdir = tempfile.TemporaryDirectory()
        self.playlist_path = str(Path(self.tmpdir.name) / "playlist.json")

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_crud_and_persistence(self):
        mgr = self.PlaylistManager(filename=self.playlist_path)
        self.assertTrue(mgr.create_playlist("Focus"))
        self.assertFalse(mgr.create_playlist("Focus"))
        self.assertFalse(mgr.create_playlist("   "))

        self.assertTrue(
            mgr.add_song("Focus", {"title": "Track One", "url": "https://example.com/1"})
        )
        self.assertTrue(mgr.add_song("Focus", "Track Two", "https://example.com/2"))
        self.assertFalse(mgr.add_song("Missing", "Track X", "https://example.com/x"))
        self.assertFalse(mgr.add_song("Focus", "Empty URL", ""))

        reloaded = self.PlaylistManager(filename=self.playlist_path)
        self.assertEqual(reloaded.list_playlist(), ["Focus"])
        self.assertEqual(len(reloaded.list_songs("Focus")), 2)

        self.assertTrue(reloaded.remove_song("Focus", "track one"))
        self.assertEqual([s["title"] for s in reloaded.list_songs("Focus")], ["Track Two"])
        self.assertFalse(reloaded.remove_song("Focus", "Nonexistent"))
        self.assertFalse(reloaded.remove_song("NoSuchList", "Track Two"))

        self.assertTrue(reloaded.delete_playlist("Focus"))
        self.assertFalse(reloaded.delete_playlist("Focus"))
        self.assertEqual(reloaded.list_playlist(), [])

    def test_preserves_legacy_and_mixed_saved_playlists(self):
        # Legacy flat {title: url} mixed with modern {playlist: [songs]}
        legacy_payload = {
            "Chill": [{"title": "Lofi Beat", "url": "https://example.com/lofi"}],
            "Old Song": "https://example.com/old",
        }
        with open(self.playlist_path, "w", encoding="utf-8") as f:
            json.dump(legacy_payload, f)

        mgr = self.PlaylistManager(filename=self.playlist_path)
        self.assertIn("Chill", mgr.playlists)
        self.assertIn("Default", mgr.playlists)
        self.assertEqual(mgr.list_songs("Chill")[0]["title"], "Lofi Beat")
        self.assertEqual(mgr.list_songs("Default")[0]["title"], "Old Song")
        self.assertEqual(mgr.list_songs("Default")[0]["url"], "https://example.com/old")

    def test_preserves_top_level_list_and_handles_corrupt_json(self):
        with open(self.playlist_path, "w", encoding="utf-8") as f:
            json.dump([{"title": "Solo", "url": "https://example.com/solo"}], f)

        mgr = self.PlaylistManager(filename=self.playlist_path)
        self.assertEqual(mgr.list_playlist(), ["Default"])
        self.assertEqual(mgr.list_songs("Default")[0]["url"], "https://example.com/solo")

        with open(self.playlist_path, "w", encoding="utf-8") as f:
            f.write("{corrupt json")
        corrupt_mgr = self.PlaylistManager(filename=self.playlist_path)
        self.assertEqual(corrupt_mgr.playlists, {})


class MusicAppOfflineTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.playlist_path = str(Path(self.tmpdir.name) / "playlist.json")

    def tearDown(self):
        self.tmpdir.cleanup()

    def _import_modules(self, entries_by_query=None, raise_exc=False):
        fake_vlc = _make_fake_vlc()
        fake_yt = _make_fake_yt_dlp(entries_by_query=entries_by_query, raise_exc=raise_exc)
        for name in ("main", "player", "ytExtractor"):
            sys.modules.pop(name, None)
        patcher = patch.dict(sys.modules, {"vlc": fake_vlc, "yt_dlp": fake_yt})
        patcher.start()
        self.addCleanup(patcher.stop)
        player_mod = importlib.import_module("player")
        yt_mod = importlib.import_module("ytExtractor")
        main_mod = importlib.import_module("main")
        return main_mod, player_mod, yt_mod, fake_vlc

    def test_yt_extractor_handles_results_none_entries_and_errors(self):
        _, _, yt_mod, _ = self._import_modules(
            entries_by_query={
                "ytsearch5:lofi": [
                    None,
                    {"title": "No URL"},
                    {"title": "Valid Track", "url": "https://stream/1", "webpage_url": "https://yt/1"},
                ]
            }
        )
        res = yt_mod.search_youtube_audio("lofi")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["title"], "Valid Track")
        self.assertEqual(yt_mod.search_youtube_audio("   "), [])

        _, _, yt_err, _ = self._import_modules(raise_exc=True)
        self.assertEqual(yt_err.search_youtube_audio("lofi"), [])

    def test_simple_player_guards_empty_url_and_clamps_volume(self):
        _, player_mod, _, fake_vlc = self._import_modules()
        with patch.object(player_mod.time, "sleep"):
            p = player_mod.simplePlayer()
            self.assertFalse(p.play(""))
            self.assertFalse(p.play(None))  # type: ignore[arg-type]
            self.assertEqual(fake_vlc._played_urls, [])

            self.assertTrue(p.play("https://stream/1"))
            self.assertEqual(fake_vlc._played_urls, ["media:https://stream/1"])
            p.set_volume(150)
            self.assertEqual(p.player.volume, 100)
            p.set_volume(-20)
            self.assertEqual(p.player.volume, 0)
            p.pause()
            self.assertEqual(p.get_state(), "State.Paused")
            p.stop()
            self.assertEqual(p.get_state(), "State.Stopped")

    def test_play_from_internet_and_playlist_flows(self):
        main_mod, player_mod, _, fake_vlc = self._import_modules(
            entries_by_query={
                "ytsearch5:chill": [
                    {"title": "Chill Track", "url": "https://stream/chill", "webpage_url": "https://yt/chill"}
                ]
            }
        )
        with patch.object(player_mod.time, "sleep"):
            app = main_mod.MusicApp(playlist_file=self.playlist_path)

            # Empty playlists handled gracefully
            out = io.StringIO()
            with redirect_stdout(out):
                asyncio.run(app.play_from_playlist())
            self.assertIn("No playlists found.", out.getvalue())

            # Create playlist, empty playback handled gracefully
            with patch("builtins.input", side_effect=["3", "MyMix"]):
                asyncio.run(app.modify_playlist())

            out = io.StringIO()
            with patch("builtins.input", side_effect=["1"]), redirect_stdout(out):
                asyncio.run(app.play_from_playlist())
            self.assertIn("Playlist 'MyMix' is empty.", out.getvalue())

            # Add song via mocked YouTube search inside modify_playlist (option 6 -> method 1)
            with patch("builtins.input", side_effect=["6", "MyMix", "1", "chill", "1"]):
                asyncio.run(app.modify_playlist())

            # View playlists (option 1) without list/dict AttributeError
            out = io.StringIO()
            with patch("builtins.input", side_effect=["1"]), redirect_stdout(out):
                asyncio.run(app.modify_playlist())
            self.assertIn("Chill Track", out.getvalue())

            # Play from playlist
            with patch("builtins.input", side_effect=["1", "1"]):
                asyncio.run(app.play_from_playlist())
            self.assertIn("media:https://stream/chill", fake_vlc._played_urls)

            # Missing track URL handled gracefully without invoking VLC play
            app.playlist_manager.playlists["MyMix"].append({"title": "Broken Track", "url": ""})
            app.playlist_manager._save_playlists()
            before_count = len(fake_vlc._played_urls)
            out = io.StringIO()
            with patch("builtins.input", side_effect=["1", "2"]), redirect_stdout(out):
                asyncio.run(app.play_from_playlist())
            self.assertIn("missing a playable URL", out.getvalue())
            self.assertEqual(len(fake_vlc._played_urls), before_count)

            # Remove song and verify persistence
            with patch("builtins.input", side_effect=["2", "MyMix", "Chill Track"]):
                asyncio.run(app.modify_playlist())
            self.assertEqual(len(app.playlist_manager.list_songs("MyMix")), 1)

            # Add song manually inside modify_playlist (option 6 -> method 2)
            with patch("builtins.input", side_effect=["6", "MyMix", "2", "Manual Song", "https://stream/manual"]):
                asyncio.run(app.modify_playlist())
            self.assertEqual(app.playlist_manager.list_songs("MyMix")[-1]["title"], "Manual Song")

            # List songs and delete playlist via menu
            out = io.StringIO()
            with patch("builtins.input", side_effect=["5", "MyMix"]), redirect_stdout(out):
                asyncio.run(app.modify_playlist())
            self.assertIn("Manual Song - https://stream/manual", out.getvalue())

            with patch("builtins.input", side_effect=["4", "MyMix"]):
                asyncio.run(app.modify_playlist())
            self.assertEqual(app.playlist_manager.list_playlist(), [])

            # Play from internet
            with patch("builtins.input", side_effect=["chill", "1"]):
                asyncio.run(app.play_from_internet())
            self.assertEqual(len(fake_vlc._played_urls), before_count + 1)


if __name__ == "__main__":
    unittest.main()
