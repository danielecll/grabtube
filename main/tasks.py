from celery import shared_task
from django.core.files.temp import NamedTemporaryFile
from ffmpy import FFmpeg
from pytubefix import request as pyrequest
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
import time
import logging
import os

logger = logging.getLogger(__name__)

@shared_task
def generate_video(v, a, s, timeout=500, max_retries=30):

    n = time.time()
    with ThreadPoolExecutor() as executor:

        future = executor.submit(download, a, suffix=".mp3")
        vfile = download(v)
        afile = future.result()

    logger.info(time.time() - n)

    newfile = NamedTemporaryFile(suffix=".mp4", delete=False)
    
    
    ff = FFmpeg(
        inputs={vfile.name: None, afile.name: None},
        outputs={newfile.name: '-y -c:v copy -c:a copy'}
    )
    ff.run()

    
    
    return os.path.basename(newfile.name)  # or however you want to return the output

def download(url, suffix=".mp4", timeout=30, max_retries=30):
    
    file_path = NamedTemporaryFile(suffix=suffix, delete=True)
    

    with open(file_path.name, "wb") as fh:
        try:
            for chunk in pyrequest.stream(url, timeout=timeout, max_retries=max_retries):
                fh.write(chunk)
                
        except HTTPError as e:
            if e.code != 404:
                raise
        except StopIteration:
            # Some adaptive streams need to be requested with sequence numbers
            for chunk in pyrequest.seq_stream(
                url,
                timeout=timeout,
                max_retries=max_retries
            ):
                
                fh.write(chunk)

    return file_path
