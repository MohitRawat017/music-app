import json
import os
from typing import Any


def _normalize_song(item: Any) -> dict[str, str] | None:
    """Normalize a saved song entry into a {'title', 'url', ...} dictionary."""
    if isinstance(item, dict):
        title = str(item.get("title") or item.get("name") or "").strip()
        url = str(item.get("url") or item.get("webpage_url") or "").strip()
        if not title and not url:
            return None
        song: dict[str, str] = {
            "title": title or "Unknown Title",
            "url": url,
        }
        if item.get("webpage_url"):
            song["webpage_url"] = str(item["webpage_url"]).strip()
        return song
    if isinstance(item, str):
        value = item.strip()
        if not value:
            return None
        return {"title": value, "url": value}
    return None


def _normalize_playlists(raw: Any) -> dict[str, list[dict[str, str]]]:
    """Normalize legacy or current saved playlist JSON structures."""
    normalized: dict[str, list[dict[str, str]]] = {}
    legacy_flat: list[dict[str, str]] = []

    if isinstance(raw, list):
        songs = [s for s in (_normalize_song(item) for item in raw) if s is not None]
        if songs:
            normalized["Default"] = songs
        return normalized

    if not isinstance(raw, dict):
        return normalized

    for key, value in raw.items():
        name = str(key).strip()
        if not name:
            continue
        if isinstance(value, list):
            normalized[name] = [
                s for s in (_normalize_song(item) for item in value) if s is not None
            ]
        elif isinstance(value, dict):
            normalized[name] = [
                {"title": str(k).strip() or "Unknown Title", "url": str(v).strip()}
                for k, v in value.items()
                if str(k).strip() or str(v).strip()
            ]
        elif isinstance(value, str):
            legacy_flat.append({"title": name, "url": value.strip()})

    if legacy_flat:
        existing = normalized.setdefault("Default", [])
        existing_pairs = {(s["title"], s["url"]) for s in existing}
        for song in legacy_flat:
            if (song["title"], song["url"]) not in existing_pairs:
                existing.append(song)
                existing_pairs.add((song["title"], song["url"]))

    return normalized


class PlaylistManager:
    """Manage named playlists persisted in a JSON file."""

    def __init__(self, filename: str = "playlist.json"):
        self.filename = filename
        self.playlists: dict[str, list[dict[str, str]]] = self._load_playlists()

    def _load_playlists(self) -> dict[str, list[dict[str, str]]]:
        """Load and normalize playlists from disk, returning {} if absent or invalid."""
        if not os.path.exists(self.filename):
            return {}
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except (OSError, json.JSONDecodeError):
            return {}
        return _normalize_playlists(raw)

    def reload(self) -> dict[str, list[dict[str, str]]]:
        """Reload playlists from disk and refresh the in-memory mapping."""
        self.playlists = self._load_playlists()
        return self.playlists

    def _save_playlists(self) -> None:
        """Persist the current playlists dictionary to disk."""
        parent = os.path.dirname(self.filename)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(self.playlists, f, indent=4)

    def create_playlist(self, name: str) -> bool:
        """Create an empty named playlist if it does not already exist."""
        clean_name = (name or "").strip()
        if not clean_name:
            print("Playlist name cannot be empty.")
            return False
        if clean_name in self.playlists:
            print(f"Playlist {clean_name} already exists.")
            return False
        self.playlists[clean_name] = []
        self._save_playlists()
        print(f"Playlist {clean_name} created.")
        return True

    def add_song(
        self,
        playlist_name: str,
        song_or_title: dict[str, Any] | str,
        url: str | None = None,
        *,
        create_if_missing: bool = False,
    ) -> bool:
        """Add a song entry to an existing (or optionally newly created) playlist."""
        clean_playlist = (playlist_name or "").strip()
        if not clean_playlist:
            print("Playlist name cannot be empty.")
            return False

        if clean_playlist not in self.playlists:
            if not create_if_missing:
                print(f"Playlist {clean_playlist} does not exist.")
                return False
            self.playlists[clean_playlist] = []

        if isinstance(song_or_title, dict):
            normalized = _normalize_song(song_or_title)
        else:
            normalized = _normalize_song({"title": song_or_title, "url": url or ""})

        if not normalized or not normalized.get("url"):
            print("Song must include a valid title and URL.")
            return False

        self.playlists[clean_playlist].append(normalized)
        self._save_playlists()
        print(f"Added {normalized['title']} to {clean_playlist}.")
        return True

    def remove_song(self, playlist_name: str, song_title: str) -> bool:
        """Remove the first matching song by title (exact, then case-insensitive)."""
        clean_playlist = (playlist_name or "").strip()
        clean_title = (song_title or "").strip()
        if clean_playlist not in self.playlists:
            print(f"Playlist {clean_playlist} does not exist.")
            return False

        songs = self.playlists[clean_playlist]
        match_idx = next(
            (i for i, song in enumerate(songs) if song.get("title") == clean_title),
            None,
        )
        if match_idx is None:
            lowered = clean_title.lower()
            match_idx = next(
                (
                    i
                    for i, song in enumerate(songs)
                    if str(song.get("title", "")).strip().lower() == lowered
                ),
                None,
            )

        if match_idx is None:
            print(f"{clean_title} not found in {clean_playlist}.")
            return False

        removed = songs.pop(match_idx)
        self._save_playlists()
        print(f"Removed {removed.get('title', clean_title)} from {clean_playlist}.")
        return True

    def list_playlist(self) -> list[str]:
        """Return all playlist names."""
        return list(self.playlists.keys())

    def list_playlists(self) -> list[str]:
        """Alias for list_playlist()."""
        return self.list_playlist()

    def list_songs(self, playlist_name: str) -> list[dict[str, str]]:
        """Return the list of song dictionaries in the given playlist."""
        return list(self.playlists.get(playlist_name, []))

    def delete_playlist(self, playlist_name: str) -> bool:
        """Delete a playlist by name if it exists."""
        clean_playlist = (playlist_name or "").strip()
        if clean_playlist not in self.playlists:
            print(f"Playlist {clean_playlist} does not exist.")
            return False
        del self.playlists[clean_playlist]
        self._save_playlists()
        print(f"Playlist {clean_playlist} deleted.")
        return True
