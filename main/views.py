import time
import subprocess
from django.shortcuts import render
import pytubefix
from .forms import urlForm
from pytubefix import YouTube
from datetime import timedelta
from pytubefix import request as pyrequest
from django.core.files.temp import NamedTemporaryFile
from django.http import JsonResponse, HttpResponseRedirect, StreamingHttpResponse
from django.urls import reverse
from .tasks import generate_video
from django.shortcuts import render
from celery.result import AsyncResult
from .content import content
from .contentd import contentd
import os
import json

t = "/home/ubuntu/grabtube/tokens/tokens.json"

proxies = {
    "http": "http://14a76fc04a161:f1303164c3@185.54.12.120:12323",
    "https": "http://14a76fc04a161:f1303164c3@185.54.12.120:12323"
}


def process(request):
    if request.method == "GET":

        v = request.GET.get('v')
        a = request.GET.get('a')
        s = request.GET.get('s')        

        task = generate_video.delay(v=v, a=a, s=s)

        return HttpResponseRedirect(reverse('processing', args=[task.id, s]))


def file_iterator(file_name, chunk_size=32768):
    with open(file_name, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            yield chunk


def video_status(request, task_id):
    task_result = AsyncResult(task_id)
    
    if task_result.status == 'SUCCESS':
        # If the video is ready, return the video URL
        video_url = task_result.result  # This is the path returned by the Celery task

        response = StreamingHttpResponse(file_iterator(video_url), content_type='video/mp4')
        response['Content-Length'] = os.path.getsize(video_url)
        response['Content-Disposition'] = 'attachment; filename=video.mp4'

        command = f"find /tmp -name '*.mp4' -type f -mmin +60 -exec rm {{}} \\; &"
        subprocess.Popen(command, shell=True)

        return response

    if task_result.status == 'RUNNING':
    # If the video is still processing, return the 'processing' status
        return JsonResponse({'status': 'processing'})

    else: 
        return JsonResponse({'status': task_result.status, 'message': task_result.traceback})

def processing_view(request, task_id, s):
    
    return render(request, 'main/video_status.html', {'task_id': task_id, 's': s})

def get_name(request):
    lang = request.GET.get("q", "en")
    if request.method == "POST":
        form = urlForm(request.POST)
        if form.is_valid():
            if form.cleaned_data["fformat"] == "mp4":
                url = form.cleaned_data["url"]
                videos = {}
                resolutions = ['480p', '1080p', '720p', '2160p']
                yt = YouTube(url, proxies=proxies)#use_oauth=True, allow_oauth_cache=True, token_file=t)
                thumbnail = yt.thumbnail_url
                size = {}
                title = yt.title
                length = str(timedelta(seconds=yt.length))
                channel=yt.author
                for res in resolutions:    
                    if res == "2160p":
                        try:
                        
                            stream = yt.streams.filter(res=res, progressive=True)[0]
                            videos["4K"] = (stream.url, stream.filesize_mb)
                            size["4K"] = stream.filesize_mb
                        except Exception as e:
                            print(e)
                            try:
                                streamv = yt.streams.filter(res=res, progressive=False)[0]
                                streama = yt.streams.filter(only_audio=True)[0]
                                videos["4K"] = (streamv.url, streama.url, "d")
                                size["4K"] = streamv.filesize_mb
                            except Exception as e:
                                print(e)
                                videos["4K"] = "U"
                                size["4K"] = 0

                    else:
                        try:

                            stream = yt.streams.filter(res=res, progressive=True)[0]
                            videos[res] = (stream.url, stream.filesize_mb)
                            size[res] = stream.filesize_mb
                        
                        except Exception as e:
                            print(e)
                            try:
                                streamv = yt.streams.filter(res=res, progressive=False)[0]
                                streama = yt.streams.filter(only_audio=True)[0]
                                videos[res] = (streamv.url, streama.url, "d")
                                size[res] = streamv.filesize_mb
                            except Exception as e:
                                print(e)
                                videos[res] = "U"
                                size[res] = 0

                return render(request, "main/downloadv.html", {"title": title, "url": videos, "thumbnail": thumbnail, "length": length, "channel": channel, "content": contentd[lang], "sizes": size})
            
            elif form.cleaned_data["fformat"] == "m4a":
                url = form.cleaned_data["url"]  
                videos = {}
                resolutions = ['48kbps', '128kbps']
                yt = YouTube(url, proxies=proxies)#use_oauth=True, allow_oauth_cache=True, token_file=t)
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
                return render(request, "main/downloada.html", {"title": title, "url": videos, "thumbnail": thumbnail, "length": length, "channel": channel, "content": contentd[lang]})
            
            elif form.cleaned_data["fformat"] == "weba":
                url = form.cleaned_data["url"]
                videos = {}
                resolutions = ['50kbps', '70kbps', '160kbps']
                yt = YouTube(url, proxies=proxies)#use_oauth=True, allow_oauth_cache=True, token_file=t)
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
                return render(request, "main/downloada.html", {"title": title, "url": videos, "thumbnail": thumbnail, "length": length, "channel": channel, "content": contentd[lang]})
            
    
    else:
        form = urlForm()

    lang = request.GET.get("q", "en")

    return render(request, "main/home.html", {"form": form, "content": content[lang], "lang": lang})
