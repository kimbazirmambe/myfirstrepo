FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir faster-whisper==1.2.1 flask==3.1.2 gunicorn==23.0.0
RUN python -c "from faster_whisper.utils import download_model; download_model('small', output_dir='/app/model')"
RUN useradd --create-home worker
COPY service.py .
USER worker
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 1 --threads 2 --timeout 600 service:app"]
