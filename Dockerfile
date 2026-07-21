FROM denoland/deno:bin AS deno

FROM python:3.11-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY --from=deno /deno /usr/local/bin/deno

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY baixar_mp3.py .
RUN mkdir -p /app/downloads

ENTRYPOINT ["python", "baixar_mp3.py"]
