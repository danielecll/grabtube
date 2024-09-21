from celery import shared_task
from django.core.files.temp import NamedTemporaryFile
from ffmpy import FFmpeg
from pytubefix import request as pyrequest

@shared_task
def generate_video(v, a, timeout=500, max_retries=30):

    vfile = NamedTemporaryFile(suffix=".mp4")
    afile = NamedTemporaryFile(suffix=".mp3")

    print(a)
    print(v)
    
    try:
        for chunk in pyrequest.stream(v, timeout, max_retries):
            vfile.write(chunk)
    except:
        for chunk in pyrequest.seq_stream(v, timeout, max_retries):
            vfile.write(chunk)
    try:
        for chunk in pyrequest.stream(a, timeout, max_retries):
            afile.write(chunk)
    except:
        for chunk in pyrequest.seq_stream(a, timeout, max_retries):
            afile.write(chunk)



    newfile = NamedTemporaryFile(suffix=".mp4", delete=False)
    
    
    ff = FFmpeg(
        inputs={vfile.name: None, afile.name: None},
        outputs={newfile.name: '-y -c:v copy -c:a copy'}
    )
    ff.run(check=True)
    
    vfile.close()
    afile.close()
    newfile.close()

    return newfile.name  # or however you want to return the output

