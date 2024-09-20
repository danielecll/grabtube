from tempfile import NamedTemporaryFile
from django.shortcuts import render
import pytubefix
from .forms import urlForm
from pytubefix import YouTube
from datetime import timedelta
from ffmpy import FFmpeg
import re
from wsgiref.util import FileWrapper
from django.http import HttpResponse
import os
from pytubefix import request as pyrequest


proxies = {
    "http": "http://14a76fc04a161:f1303164c3@185.54.12.120:12323",
    "https": "http://14a76fc04a161:f1303164c3@185.54.12.120:12323"
}


def s(filename: str) -> str:
    invalid_chars = r'[\/:*?"<>|]'
    sanitized_filename = re.sub(invalid_chars, '', filename)
    sanitized_filename = sanitized_filename.replace(' ', '_')
    sanitized_filename = sanitized_filename[:20]
    
    return sanitized_filename

def process(request):
    if request.method == "GET":

        v = request.GET.get('v')
        a = request.GET.get('a')
        
        vn = s(v) 
        an = s(a) 
        try:
            vnewfile = NamedTemporaryFile(suffix=".mp4")
            anewfile = NamedTemporaryFile(suffix=".mp3")
            with open(vnewfile.name, 'wb') as vfile:
                try:
                    for chunk in pyrequest.stream(v, 30, 5):
                        vfile.write(chunk)
                except:
                    # Some adaptive streams need to be requested with sequence numbers
                    for chunk in pyrequest.seq_stream(v, 30, 5):
                        # reduce the (bytes) remainder by the length of the chunk.
                        # send to the on_progress callback.
                        vfile.write(chunk)
                        


            with open(anewfile.name, 'wb') as afile:
                try:
                    for chunk in pyrequest.stream(a, 30, 5):
                        afile.write(chunk)
                except:
                    # Some adaptive streams need to be requested with sequence numbers
                    for chunk in pyrequest.seq_stream(a, 30, 5):
                        # reduce the (bytes) remainder by the length of the chunk.
                        # send to the on_progress callback.
                        afile.write(chunk)

            newfile = NamedTemporaryFile(suffix=".mp4")
            
            ff = FFmpeg(
                inputs={vnewfile.name: None, anewfile.name: None},
                outputs={newfile.name: '-y -c:v copy -c:a copy'}
            )
            ff.run()


        

            file = FileWrapper(open(newfile.name, 'rb'))
            response = HttpResponse(file, content_type='video/mp4')
            response['Content-Disposition'] = 'attachment; filename=my_video.mp4'
            return response
        
        except Exception as e:
            raise e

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
