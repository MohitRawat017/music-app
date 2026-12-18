# Music App

A small terminal music player built with Python, VLC (`python-vlc`), and
`yt-dlp`. Search YouTube for a song, manage named playlists in `playlist.json`,
and stream audio playback through VLC.

## Files

```text
music-app/
├── main.py             # Interactive menu: YouTube search, playlist playback, playlist management
├── player.py           # simplePlayer wrapper around python-vlc
├── ytExtractor.py      # YouTube search using yt-dlp (returns up to 5 audio streams)
├── playlist.py         # PlaylistManager (JSON file storage with legacy format normalization)
├── tests/
│   └── test_music_app.py  # Offline regression tests with mocked vlc and yt_dlp
├── requirements.txt
└── README.md
```

## Requirements and setup

- Python 3.x
- **VLC desktop application** installed and matching the Python architecture
  (`python-vlc` needs the VLC shared libraries, not only the Python package)
- `yt-dlp` and `python-vlc` (see `requirements.txt`)
- An internet connection for YouTube search and an audio output device

```bash
git clone https://github.com/MohitRawat017/music-app.git
cd music-app
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

On Windows, `player.py` adds `C:\Program Files\VideoLan\VLC` to the DLL search
path if that folder exists. On other systems, VLC must be installed where
`python-vlc` can find it.

## Menu options

1. **Play music from Internet** — search YouTube via `yt-dlp` (`ytsearch5`),
   list the titles, and play the chosen audio URL through VLC.
2. **Play music from Playlist** — select a saved playlist from `playlist.json`,
   choose a track, and play its URL through VLC. Empty playlists and tracks
   without a playable URL are handled gracefully.
3. **Modify Playlist** — view playlists, remove a song, create or delete a
   playlist, list songs in a playlist, or add a song (via YouTube search or
   manual title and URL). Legacy flat `{title: url}` entries in `playlist.json`
   are preserved under a `"Default"` playlist on load.
4. **Exit**.

## How playback works

- `player.py` creates a VLC instance and one media player, then exposes `play`,
  `pause`, `stop`, `set_volume`, and `get_state`.
- `ytExtractor.py` uses `yt_dlp.YoutubeDL` with `download=False` and
  `format='bestaudio/best'` to resolve stream URLs.
- The app is a single-user CLI; it does not download or cache audio files.

## Tests

Run the offline regression suite (mocks `vlc` and `yt_dlp` in memory so no
VLC installation or network access is needed):

```bash
python -m unittest discover -s tests -v
```

## Known limitations

- **YouTube stream expiry and changes:** saved direct audio stream URLs from
  YouTube can expire over time; `yt-dlp` search can also require updates
  (`pip install -U yt-dlp`).
- **VLC dependency:** runtime playback requires desktop VLC libraries; the
  script exits with an import/DLL error if VLC is missing.
- **Platform setup:** the Windows DLL path assumes the default VLC directory
  when present; other platforms rely on the system VLC installation being
  discoverable.
- **No license file** is present in this repository.

## License

No license file is included. Add a license before distributing or reusing the
code.
