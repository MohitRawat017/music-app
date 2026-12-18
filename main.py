import asyncio

from player import simplePlayer
from playlist import PlaylistManager
from ytExtractor import search_youtube_audio


class MusicApp:
    """Interactive terminal music player combining YouTube search, playlists, and VLC."""

    def __init__(self, playlist_file: str = "playlist.json"):
        self.internet_player = simplePlayer()
        self.playlist_manager = PlaylistManager(filename=playlist_file)

    async def main_menu(self) -> None:
        while True:
            print("\n=== Music Player ===")
            print("1: Play music from Internet")
            print("2: Play music from Playlist")
            print("3: Modify Playlist")
            print("4: Exit")

            choice = input("Select an option: ").strip()

            if choice == "1":
                await self.play_from_internet()
            elif choice == "2":
                await self.play_from_playlist()
            elif choice == "3":
                await self.modify_playlist()
            elif choice == "4":
                print("Exiting Music Player...")
                break
            else:
                print("Invalid choice. Please try again.")

    async def play_from_internet(self) -> None:
        search_query = input("Enter song name: ").strip()
        if not search_query:
            print("Search query cannot be empty.")
            return

        results = search_youtube_audio(search_query=search_query)
        if not results:
            print("No results found.")
            return

        print("\nSearch Results")
        for i, r in enumerate(results, start=1):
            print(f"{i}. {r.get('title', 'Unknown Title')}")

        try:
            choice = int(input("\nChoose a song number: ").strip()) - 1
        except ValueError:
            print("Invalid input.")
            return

        if not 0 <= choice < len(results):
            print("Invalid selection.")
            return

        selected = results[choice]
        url = selected.get("url")
        if not url:
            print("Selected track has no playable URL.")
            return

        print(f"Playing: {selected.get('title', 'Unknown Title')}")
        self.internet_player.play(url)

    async def play_from_playlist(self) -> None:
        self.playlist_manager.reload()
        playlist_names = self.playlist_manager.list_playlist()

        if not playlist_names:
            print("No playlists found.")
            return

        print("\n-- Playlists --")
        for index, name in enumerate(playlist_names, start=1):
            count = len(self.playlist_manager.list_songs(name))
            print(f"{index}. {name} ({count} tracks)")

        try:
            playlist_choice = int(input("Select playlist number: ").strip()) - 1
        except ValueError:
            print("Invalid input.")
            return

        if not 0 <= playlist_choice < len(playlist_names):
            print("Invalid selection.")
            return

        selected_playlist = playlist_names[playlist_choice]
        songs = self.playlist_manager.list_songs(selected_playlist)
        if not songs:
            print(f"Playlist '{selected_playlist}' is empty.")
            return

        print(f"\n-- {selected_playlist} --")
        for index, song in enumerate(songs, start=1):
            print(f"{index}. {song.get('title', 'Unknown Title')}")

        try:
            song_choice = int(input("Select song number: ").strip()) - 1
        except ValueError:
            print("Invalid input.")
            return

        if not 0 <= song_choice < len(songs):
            print("Invalid selection.")
            return

        selected_song = songs[song_choice]
        title = selected_song.get("title", "Unknown Title")
        url = (selected_song.get("url") or "").strip()
        if not url:
            print(f"Track '{title}' is missing a playable URL.")
            return

        print(f"Playing: {title}")
        self.internet_player.play(url)

    def _add_song_flow(self) -> None:
        playlist_name = input("Enter playlist name: ").strip()
        if not playlist_name:
            print("Playlist name cannot be empty.")
            return
        if playlist_name not in self.playlist_manager.playlists:
            print(f"Playlist {playlist_name} does not exist.")
            return

        print("1: Search YouTube and add song")
        print("2: Enter song title and URL manually")
        mode = input("Choose add method: ").strip()

        if mode == "1":
            query = input("Enter song name to search: ").strip()
            results = search_youtube_audio(search_query=query)
            if not results:
                print("No results found.")
                return
            for i, r in enumerate(results, start=1):
                print(f"{i}. {r.get('title', 'Unknown Title')}")
            try:
                choice = int(input("Choose a song number: ").strip()) - 1
            except ValueError:
                print("Invalid input.")
                return
            if not 0 <= choice < len(results):
                print("Invalid selection.")
                return
            self.playlist_manager.add_song(playlist_name, results[choice])
        elif mode == "2":
            title = input("Enter song title: ").strip()
            url = input("Enter song URL: ").strip()
            self.playlist_manager.add_song(playlist_name, title, url)
        else:
            print("Invalid choice.")

    async def modify_playlist(self) -> None:
        print("\n1: View Playlists")
        print("2: Remove Song")
        print("3: Create Playlist")
        print("4: Delete Playlist")
        print("5: List Songs in Playlist")
        print("6: Add Song to Playlist")
        print("7: Exit")

        choice = input("Select an option: ").strip()

        if choice == "1":
            self.playlist_manager.reload()
            if not self.playlist_manager.playlists:
                print("No playlists found.")
            else:
                for name, songs in self.playlist_manager.playlists.items():
                    print(f"{name}: {len(songs)} song(s)")
                    for song in songs:
                        print(f"  - {song.get('title', 'Unknown Title')} ({song.get('url', '')})")
        elif choice == "2":
            playlist_name = input("Enter playlist name: ").strip()
            song_title = input("Enter song title to remove: ").strip()
            self.playlist_manager.remove_song(playlist_name, song_title)
        elif choice == "3":
            playlist_name = input("Enter new playlist name: ").strip()
            self.playlist_manager.create_playlist(playlist_name)
        elif choice == "4":
            playlist_name = input("Enter playlist name to delete: ").strip()
            self.playlist_manager.delete_playlist(playlist_name)
        elif choice == "5":
            playlist_name = input("Enter playlist name to list songs: ").strip()
            songs = self.playlist_manager.list_songs(playlist_name)
            if not songs:
                print(f"No songs found in {playlist_name}.")
            else:
                for song in songs:
                    print(f"{song.get('title', 'Unknown Title')} - {song.get('url', '')}")
        elif choice == "6":
            self._add_song_flow()
        elif choice == "7":
            print("Exiting Playlist Manager.")
            return
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    app = MusicApp()
    asyncio.run(app.main_menu())
