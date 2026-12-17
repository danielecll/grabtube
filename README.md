# GrabTube (Backend Service)

**GrabTube** is a backend service built with **Django** and **Celery** designed to handle high-resolution YouTube video downloads. 

Because YouTube stopped serving video streams above **720p** with embedded audio (using adaptive streaming / DASH to separate video and audio tracks), this backend automates the process of fetching the separate high-definition video and audio streams and merging them into a single, ready-to-download media file asynchronously.

---

## Why This Exists

For resolutions higher than 720p (1080p, 1440p, 4K), YouTube delivers video-only and audio-only streams separately. Downloading these directly results in silent videos or fragmented files. 

GrabTube's backend bridges this gap by offloading the heavy lifting—stream extraction, downloading, and muxing (merging audio and video)—to background workers, keeping the web interface responsive while processing large media files.

---

## Technology Stack & Architecture

This repository focuses on the backend infrastructure and asynchronous processing pipeline:

* **Django:** Acts as the core web framework, managing URL routing, form handling, template rendering (including video processing status pages), and serving static assets.
* **Celery:** Powers the distributed task queue (`grabtube/celery.py` and `main/tasks.py`). Since downloading and merging HD video/audio streams is I/O and CPU intensive, Celery ensures these operations run asynchronously in the background without blocking HTTP requests.
* **Message Broker (e.g., Redis / RabbitMQ):** Coordinates task distribution between the Django application and Celery workers.
* **Media Extraction & Merging:** Uses stream-fetching logic (`main/content.py` / `main/contentd.py`) combined with video/audio muxing to output complete, playable files above 720p.
* **Gunicorn / WSGI:** Production-ready WSGI entry point (`grabtube/wsgi.py`) for deployment.

---

## Project Structure

```text
grabtube/
├── grabtube/
│   ├── celery.py          # Celery app configuration and task autodiscovery
│   ├── settings.py        # Django settings, static files, and broker config
│   ├── urls.py            # Root URL routing
│   └── wsgi.py            # WSGI entry point
├── main/
│   ├── content.py         # Core media extraction and stream handling logic
│   ├── contentd.py        # Download/processing helpers
│   ├── tasks.py           # Asynchronous Celery tasks (fetch & merge streams)
│   ├── views.py           # Request handlers and status polling endpoints
│   ├── forms.py           # Input validation forms
│   ├── urls.py            # App-level routes
│   └── templates/         # Basic templates (home, downloada, downloadv, video_status)
├── static/                # CSS, images, and static assets
├── manage.py              # Django management script
└── requirements.txt       # Python dependencies
```

---

## Prerequisites

* **Python 3.12+**
* **FFmpeg** (installed and available in your system `PATH` for merging video and audio tracks)
* A running **Celery Broker** (such as Redis or RabbitMQ)

---

## Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/grabtube.git
   cd grabtube
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Run database migrations:**
   ```bash
   python manage.py migrate
   ```

4. **Start the Celery worker:**
   Open a terminal and run:
   ```bash
   celery -A grabtube worker --loglevel=info
   ```

5. **Start the Django development server:**
   In a separate terminal, run:
   ```bash
   python manage.py runserver
   ```

---

## Disclaimer

This project is intended strictly for **educational purposes** to demonstrate asynchronous task processing, backend architecture with Django and Celery, and automated media stream muxing. Please respect YouTube's Terms of Service and copyright laws when downloading content.

---

## License

Distributed under the **MIT** License.
