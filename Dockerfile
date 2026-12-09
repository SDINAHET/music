FROM denoland/deno:bin AS deno
FROM python:3.12-slim
COPY --from=deno /deno /usr/local/bin/deno
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg ca-certificates && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir flask 'yt-dlp[default]'
WORKDIR /app
COPY app.py index.html ./
RUN useradd -m -u 10001 app && mkdir /downloads && chown app:app /downloads
USER app
EXPOSE 8080
CMD ["python", "app.py"]
