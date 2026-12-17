FROM python:3.12-alpine

# Standard library only: nothing is installed or downloaded at runtime.
WORKDIR /app
COPY bridge.py run.py ./

RUN mkdir -p /data/govee_lan /config
CMD ["python3", "-u", "/app/run.py"]
