from player import simplePlayer
import asyncio # what does this do ????
from playlist import PlaylistManager
from ytExtractor import search_youtube_audio

class MusicApp:
    def __init__(self):
        self.internet_player = simplePlayer()
        self.playlist_manager = PlaylistManager()
    
    async def main_menu(self):
        while True:
            print("\n=== Music Player ===")
            print("1: Play music from Internet")
            print("2: Play music from Playlist")
            print("3: Modify Playlist")
            print("4: Exit")

            choice = input("Select an option: ")  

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

    async def play_from_internet(self):
        search_query = input("Enter song name: ")
        results = search_youtube_audio(search_query=search_query)

        if not results:
            print("no result found. ")
            return
        
        print("\nSearch Results")
        for i,r in enumerate(results,start =1):
            print(f"{i}. {r['title']}") #type:ignore

        try:
            choice = int(input("\n Choose a song number:")) -1 
            if 0 <=  choice < len(results):
                selected = results[choice]
                print(f"Playing: {selected['title']}") #type:ignore
                self.internet_player.play(selected['url'])#type:ignore

        except ValueError:
            print("Invalid input .")

    async def play_from_playlist(self):
        playlist = self.playlist_manager._load_playlists()

        if not playlist:
            print("Playlist is empty.")
            return

        print("\n --Playlist--")
        for index,(name,url) in enumerate(playlist.items(),start=1):
            print(f"{index}. {name}")

        try:
            choice = int(input("select song number: ")) -1 
            if 0 <= choice <len(playlist):
                song_name = list(playlist.keys())[choice]
                url = playlist[song_name]
                print(f"Playing: {song_name}")
                self.internet_player.play(url)
            else:
                print("Invalid selection")
        
        except ValueError:
            print("Invalid input.")

    async def modify_playlist(self):
        print("\n1: View Playlist")
        print("2: Remove Song")
        print("3: create Playlist")
        print("4: Delete Playlist")
        print("5: list songs in playlist")
        print("6: Exit")

        choice = input("Select an option: ")

        if choice == "1":
            playlist = self.playlist_manager._load_playlists()
            if not playlist:
                print("Playlist is empty.")
            else:
                for name, url in playlist.items():
                    print(f"{name}: {url}")

        elif choice == "2":
            playlist_name = input("Enter playlist name: ")
            song_title = input("Enter song title to remove: ")
            self.playlist_manager.remove_song(playlist_name, song_title)
        
        elif choice == "3":
            playlist_name = input("Enter new playlist name: ")
            self.playlist_manager.create_playlist(playlist_name)
        
        elif choice == "4":
            playlist_name = input("Enter playlist name to delete: ")
            self.playlist_manager.delete_playlist(playlist_name)
        
        elif choice == "5":
            playlist_name = input("Enter playlist name to list songs: ")
            songs = self.playlist_manager.list_songs(playlist_name)
            if not songs:
                print(f"No songs found in {playlist_name}.")
            else:
                for song in songs:
                    print(f"{song['title']} - {song['url']}")
        
        elif choice == "6":
            print("Exiting Playlist Manager.")
            return
        else:
            print("Invalid choice. Please try again.")
        
if __name__ == "__main__":
    app = MusicApp()
    asyncio.run(app.main_menu())

