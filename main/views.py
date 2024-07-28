from pytube. innertube import _default_clients

_default_clients[ "ANDROID"][ "context"]["client"]["clientVersion"] = "19.08.35"
_default_clients["IOS"]["context"]["client"]["clientVersion"] = "19.08.35"
_default_clients[ "ANDROID_EMBED"][ "context"][ "client"]["clientVersion"] = "19.08.35"
_default_clients[ "IOS_EMBED"][ "context"]["client"]["clientVersion"] = "19.08.35"
_default_clients["IOS_MUSIC"][ "context"]["client"]["clientVersion"] = "6.41"
_default_clients[ "ANDROID_MUSIC"] = _default_clients[ "ANDROID_CREATOR" ]

from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
import requests
from .forms import urlForm
from pytube import YouTube
from datetime import timedelta

def get_name(request):
    if request.method == "POST":
        form = urlForm(request.POST)
        if form.is_valid():
            if form.cleaned_data["_format"] == "mp4":
                url = form.cleaned_data["url"]
                videos = {}
                resolutions = ['144p', '480p', '240p', '720p', '360p', '1080p']
                yt = YouTube(url)
                thumbnail = yt.thumbnail_url
                title = yt.title
                length = str(timedelta(seconds=yt.length))
                channel=yt.author
                for res in resolutions:                    
                    try:
                        
                        stream = yt.streams.filter(res=res, progressive=True)[0]
                        _url = stream.url
                        videos[res] = (_url, stream.filesize_mb)
                    except:
                        videos[res] = "Not available for this video" 
                    	

    
    
                # Fetch the video content
                return render(request, "main/downloadv.html", {"title": title, "url": videos, "thumbnail": thumbnail, "length": length, "channel": channel})
            
            elif form.cleaned_data["_format"] == "m4a":
                url = form.cleaned_data["url"]
                videos = {}
                resolutions = ['48kbps', '128kbps']
                yt = YouTube(url)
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
                        videos[res] = "Not available for this video" 
                    

    
    
                # Fetch the video content
                return render(request, "main/downloada.html", {"title": title, "url": videos, "thumbnail": thumbnail, "length": length, "channel": channel})
            
            elif form.cleaned_data["_format"] == "weba":
                url = form.cleaned_data["url"]
                videos = {}
                resolutions = ['50kbps', '70kbps', '160kbps']
                yt = YouTube(url)
                thumbnail = yt.thumbnail_url
                title = yt.title
                length = str(timedelta(seconds=yt.length))
                channel=yt.author
                print(length)
                for res in resolutions:                    
                    try:
                        stream = yt.streams.filter(abr=res)[0]
                        
                        _url = stream.url
                        videos[res] = (_url, stream.filesize_mb)
                    except:
                        videos[res] = "Not available for this video" 
                    

    
    
                # Fetch the video content
                return render(request, "main/downloada.html", {"title": title, "url": videos, "thumbnail": thumbnail, "length": length, "channel": channel})
            
    
    else:
        form = urlForm()

    
    return render(request, "main/home.html", {"form": form})

