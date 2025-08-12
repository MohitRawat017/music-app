import os
import sys

#add VLC's installation folder to DLL search path 
if sys.platform.startswith('win'):
    vlc_path = r"C:\Program Files\VideoLan\VLC"
    os.add_dll_directory(vlc_path)



import time 
import vlc

class simplePlayer():
    def __init__(self) :
    # create a vlc instance and media player
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new() #type:ignore
        self._current_media = None


    def play(self,media_url:str):
    # starts the playback of the media_url 
        # create a media and start playback
        media = self.instance.media_new(media_url) #type:ignore
        self.player.set_media(media)
        self.player.play()
        self._current_media = media
        # small sleep to allow VLC to change state (platform-dependent)
        time.sleep(0.3)


    def pause(self):
    # toggle or pause the player
        self.player.pause()

    def stop(self) :
    # stop playback and reset the state ( back to the first option menu)
        try:
            self.player.stop()
        finally:
            self._current_media = None

    def set_volume(self,volume:int) :
    # set 0-100 volume 
        vol = max(0,min(100,int(volume)))
        self.player.audio_set_volume(vol)

    def get_state(self) -> str:
    # returns a simple state string like : playing , paused , stopped , ended ....
        state = self.player.get_state() #returns vlc.State enum 
        return str(state)