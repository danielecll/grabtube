from django.shortcuts import render
import pytubefix
from .forms import urlForm
from pytubefix import YouTube
from datetime import timedelta
from ffmpy import FFmpeg
from django.http import FileResponse
from pytubefix import request as pyrequest
from django.core.files.temp import NamedTemporaryFile



proxies = {
    "http": "http://14a76fc04a161:f1303164c3@185.54.12.120:12323",
    "https": "http://14a76fc04a161:f1303164c3@185.54.12.120:12323"
}


def download_file(v, suffix, timeout=500, max_retries=10000):
    vfile = NamedTemporaryFile(suffix=suffix)
    try:
        for chunk in pyrequest.stream(v, timeout, max_retries):
            vfile.write(chunk)  
                  
    except:
        for i in range(5):
        # Some adaptive streams need to be requested with sequence numbers
            try:
                for chunk in pyrequest.seq_stream(v, timeout, max_retries):
                    vfile.write(chunk)
                break
                
            except IncompleteRead:
                continue
            

            
    
                
    return vfile

async def process(request):
    if request.method == "GET":

        v = request.GET.get('v')
        a = request.GET.get('a')
        
        vfile = download_file(v, ".mp4")
        afile = download_file(a, ".mp3")
            

        newfile = NamedTemporaryFile(suffix=".mp4")
            
        ff = FFmpeg(
            inputs={vfile.name: None, afile.name: None},
            outputs={newfile.name: '-y -c:v copy -c:a copy'}
        )
        ff.run()

        response = FileResponse(newfile, as_attachment=True)

        # Optional: Set the filename for the download (you can customize the file name)
        response['Content-Disposition'] = f'attachment; filename="video.mp4"'

        return response
        

def get_name(request):
    if request.method == "POST":
        form = urlForm(request.POST)
        if form.is_valid():
            if form.cleaned_data["_format"] == "mp4":
                url = form.cleaned_data["url"]
                videos = {}
                resolutions = ['480p', '1080p', '720p', '2160p']
                yt = YouTube(url, proxies=proxies)
                thumbnail = yt.thumbnail_url
                title = yt.title
                length = str(timedelta(seconds=yt.length))
                channel=yt.author
                for res in resolutions:    
                    if res == "2160p":
                        try:
                        
                            stream = yt.streams.filter(res=res, progressive=True)[0]
                            videos["4K"] = (stream.url, stream.filesize_mb)
                        
                        except:
                            try:
                                streamv = yt.streams.filter(res=res, progressive=False)[0]
                                streama = yt.streams.filter(only_audio=True)[0]
                                videos["4K"] = (streamv.url, streama.url, "d")
                            except:
                                videos["4K"] = "U"
                                
                    else:
                        try:
                        
                            stream = yt.streams.filter(res=res, progressive=True)[0]
                            videos[res] = (stream.url, stream.filesize_mb)
                        
                        except:
                            try:
                                streamv = yt.streams.filter(res=res, progressive=False)[0]
                                streama = yt.streams.filter(only_audio=True)[0]
                                videos[res] = (streamv.url, streama.url, "d")
                            except:
                                videos[res] = "U"
                        

                return render(request, "main/downloadv.html", {"title": title, "url": videos, "thumbnail": thumbnail, "length": length, "channel": channel})
            
            elif form.cleaned_data["_format"] == "m4a":
                url = form.cleaned_data["url"]  
                videos = {}
                resolutions = ['48kbps', '128kbps']
                yt = YouTube(url, proxies=proxies)
                thumbnail = yt.thumbnail_url
                title = yt.title
                length = str(timedelta(seconds=yt.length))
                channel=yt.author
                for res in resolutions:                    
                    try:
                        stream = yt.streams.filter(abr=res)[0]
                        
                        _url = stream.url
                        videos[res] = (_url, stream.filesize_mb)
                    except:
                        videos[res] = "U" 
                    

    
    
                # Fetch the video content
                return render(request, "main/downloada.html", {"title": title, "url": videos, "thumbnail": thumbnail, "length": length, "channel": channel})
            
            elif form.cleaned_data["_format"] == "weba":
                url = form.cleaned_data["url"]
                videos = {}
                resolutions = ['50kbps', '70kbps', '160kbps']
                yt = YouTube(url, proxies=proxies)
                thumbnail = yt.thumbnail_url
                title = yt.title
                length = str(timedelta(seconds=yt.length))
                channel=yt.author
                for res in resolutions:                    
                    try:
                        stream = yt.streams.filter(abr=res)[0]
                        
                        _url = stream.url
                        videos[res] = (_url, stream.filesize_mb)
                    except:
                        videos[res] = "U" 
                    

    
    
                # Fetch the video content
                return render(request, "main/downloada.html", {"title": title, "url": videos, "thumbnail": thumbnail, "length": length, "channel": channel})
            
    
    else:
        form = urlForm()

    
    return render(request, "main/home.html", {"form": form})

