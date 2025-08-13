import json
import os 

class PlaylistManager:
    def __init__(self , filename="playlist.json"):
        self.filename = filename 
        self.playlists = self._load_playlists() # type:ignore

    def _load_playlists(self):
        #load playlist from files  or create an empty structure .
        if os.path.exists(self.filename):
            with open(self.filename,"r") as f:
                return json.load(f)
        return {}
        # i don't get what this functions does ????
    
    def _save_playlists(self):
        #save playlists to file.
        with open(self.filename,"w") as f:
            json.dump(self.playlists,f,indent=4)
            # what does this dump do ???
        
    def create_playlist(self,name):
        #create a new empty playlist 
        if name not in self.playlists:
            self.playlists[name] = []
            self._save_playlists()
            print(f"Playlist {name} created.")
        else:
            print(f"Playlist {name} aready exists")
    
    def remove_song(self,playlist_name,song_title):
        #remove a song from the playlist
        if playlist_name in self.playlists:
            songs = self.playlists[playlist_name]
            for song in songs:
                if song['title'] == song_title:
                    songs.remove(song)
                    self._save_playlists()
                    print(f"Removed {song_title} from {playlist_name}.")
                    return
            print(f"{song_title} not found in {playlist_name}.")
        else:
            print(f"Playlist {playlist_name} does not exist.")

    def list_playlist(self):
        return list(self.playlists.keys())
    
    def list_songs(self,playlist_name):
        return self.playlists.get(playlist_name,[]) 
        # hmm what does this function do ???

    def delete_playlist(self,playlist_name):
        if playlist_name in self.playlists:
            del self.playlists[playlist_name]
            self._save_playlists()
            # print(f"Playlist {playlist_name} deleted .")