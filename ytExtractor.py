from yt_dlp import YoutubeDL

# so bascially this library is used to get the url from youtube
def search_youtube_audio(search_query,max_result=5):
    ydl_opts = {
        'format' : 'bestaudio/best',
        'noplaylist':True,
        'quiet':True,
        'outtmpl':r'C:\Users\hp\Music\python',
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch{max_result}:{search_query}",download=False)

    except Exception as e:
        return None,None
    
    if not info:
        return None,None
    
    if 'entries' in info :
        result = []
        for entry in info['entries']:
            result.append({
                'title':entry.get('title','Unknown Title'),
                'url':entry.get('url'),
                'webpage_url':entry.get('webpage_url'),
            })
        return result
    else:
        return []
    

    
