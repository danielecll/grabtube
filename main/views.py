from django.shortcuts import render
from .forms import urlForm
import requests
from pytubefix import YouTube, helpers
from datetime import timedelta
from django.http import StreamingHttpResponse, Http404
from ffmpy import FFmpeg
from fake_useragent import UserAgent
import re
from wsgiref.util import FileWrapper
from django.http import HttpResponse, HttpResponseNotFound
import os
from django.core.files.temp import NamedTemporaryFile

proxies = {
    "http": "http://14a76fc04a161:f1303164c3@185.54.12.120:12323",
    "https": "http://14a76fc04a161:f1303164c3@185.54.12.120:12323"
}

ua = UserAgent()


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
        headers = {'User-Agent': ua.chrome}
        try:
            vnewfile = NamedTemporaryFile(suffix='.mp4')
            anewfile = NamedTemporaryFile(suffix='.mp3')
            with requests.get(v, headers=headers, proxies=proxies) as r:
                r.raise_for_status()
                with open(vnewfile.name, 'wb') as file:
                    file.write(r.content)


            with requests.get(a, headers=headers, proxies=proxies) as r:
                r.raise_for_status()
                with open(anewfile.name, 'wb') as file:
                    file.write(r.content)
            newfile = NamedTemporaryFile(suffix='.mp4')

            ff = FFmpeg(
                inputs={vn + ".mp4": None, an + ".mp3": None},
                outputs={newfile.name + "merge.mp4": '-c:v copy -c:a copy'}
            )
            ff.run()




            file = FileWrapper(newfile)
            response = HttpResponse(file, content_type='video/mp4', )
            response['Content-Disposition'] = 'attachment; filename=my_video.mp4'
            return response
        except Exception as e:
            print(e)
            try:
                os.delete(vn + ".mp4")
                os.delete(an + ".mp3")

            except:
                pass
            raise Exception

def get_name(request):
    if request.method == "POST":
        form = urlForm(request.POST)
        if form.is_valid():
            if form.cleaned_data["_format"] == "mp4":
                url = form.cleaned_data["url"]
                videos = {}
                resolutions = ['144p', '480p', '240p', '720p', '360p', '1080p']
                yt = YouTube(url, proxies=proxies)
                thumbnail = yt.thumbnail_url
                title = yt.title
                length = str(timedelta(seconds=yt.length))
                channel=yt.author
                for res in resolutions:
                    try:
                        stream = yt.streams.filter(res=res, progressive=True)[0]
                        videos[res] = (stream.url, stream.filesize_mb)

                    except:
                        streamv = yt.streams.filter(res=res, progressive=False)[0]
                        streama = yt.streams.filter(only_audio=True)[0]
                        videos[res] = (streamv.url, streama.url, "d")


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
                        videos[res] = "Not available for this video"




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
