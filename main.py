from player import simplePlayer
from ytExtractor import search_youtube_audio
import time 

if __name__=="__main__":
    search_query = input("Enter song name: ")
    results = search_youtube_audio(search_query=search_query)

    if not results:
        print("No result found")
    else:
        print("\n Search Results")
        for i,r in enumerate(results,start=1):
            print(f"{i}. {r['title']}") #type:ignore

        choice = int(input("\n Choose a song number : ")) - 1
        if 0 <= choice < len(results):
            selected = results[choice]
            print(f"playing: {selected['title']}") 
            p = simplePlayer()
            p.play(selected['url'])
            time.sleep(30)
            p.stop()
        else:
            print("Invalid choice.")