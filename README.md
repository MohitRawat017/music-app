# Music App

A small terminal music player built with Python, VLC (`python-vlc`), and
`yt-dlp`. Search YouTube for a song, choose a result, and play the audio stream
through VLC. Playlist management is started but incomplete (see Limitations).

## Files

```text
music-app/
├── main.py         # Menu loop: play from YouTube, play from playlist, modify playlist
├── player.py       # simplePlayer wrapper around python-vlc
├── ytExtractor.py  # YouTube search using yt-dlp (returns up to 5 audio streams)
├── playlist.py     # PlaylistManager (JSON file storage)
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.x
- **VLC desktop application** installed and matching the Python architecture
  (`python-vlc` needs the VLC libraries, not only the Python package)
- `yt-dlp` and `python-vlc` (see `requirements.txt`)
- An internet connection for YouTube search and an audio output device

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

On Windows, `player.py` adds `C:\Program Files\VideoLan\VLC` to the DLL search
path. On other systems, VLC must be installed where `python-vlc` can find it.

## Menu options

1. **Play music from Internet** — search YouTube via `yt-dlp` (`ytsearch5`),
   list the titles, and play the chosen audio URL through VLC.
2. **Play music from Playlist** — currently reads a name-to-URL mapping (see
   Limitations).
3. **Modify Playlist** — view, create, delete, remove a song, or list songs in a
   playlist. Stored in `playlist.json` in the current directory.
4. **Exit**.

## How playback works

- `player.py` creates a VLC instance and one media player, then exposes `play`,
  `pause`, `stop`, `set_volume`, and `get_state`.
- `ytExtractor.py` uses `yt_dlp.YoutubeDL` with `download=False` and
  `format='bestaudio/best'` to resolve stream URLs.
- The app is a single-user CLI; it does not download or cache audio files.

## Known limitations and bugs

- **Playlist storage mismatch:** `create_playlist` stores an empty list, while
  `play_from_playlist` iterates `.items()` and expects a name-to-URL mapping.
  There is also no "add song to playlist" menu action, and `remove_song` expects
  song dictionaries with a `title` key. Playlist playback and removal are
  therefore incomplete.
- **YouTube changes:** `yt-dlp` search can break when YouTube changes its
  pages; update `yt-dlp` with `pip install -U yt-dlp`.
- **VLC dependency:** playback requires the VLC desktop libraries; the script
  exits with an import/DLL error if VLC is missing.
- **Platform setup:** the Windows DLL path is hardcoded; other platforms rely on
  the system VLC installation being discoverable.
- **No automated tests:** this repository contains no test suite.
- **No license file** is present in this repository.

## License

No license file is included. Add a license before distributing or reusing the
code.
