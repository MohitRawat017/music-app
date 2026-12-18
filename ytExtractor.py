from yt_dlp import YoutubeDL


def search_youtube_audio(search_query: str, max_result: int = 5) -> list[dict]:
    """Search YouTube via yt-dlp without downloading and return playable audio entries."""
    query = (search_query or "").strip()
    if not query:
        return []

    ydl_opts = {
        "format": "bestaudio/best",
        "noplaylist": True,
        "quiet": True,
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch{max_result}:{query}", download=False)
    except Exception:
        return []

    if not info or "entries" not in info or not info["entries"]:
        return []

    results = []
    for entry in info["entries"]:
        if not isinstance(entry, dict):
            continue
        stream_url = entry.get("url") or entry.get("webpage_url")
        if not stream_url:
            continue
        results.append(
            {
                "title": entry.get("title") or "Unknown Title",
                "url": stream_url,
                "webpage_url": entry.get("webpage_url"),
            }
        )
    return results
