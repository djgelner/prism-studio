FROM python:3.12-slim-trixie@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
COPY wheels /opt/wheels/
COPY requirements.txt /opt/requirements.txt
RUN python -I -m pip install --no-index --no-cache-dir --disable-pip-version-check --no-compile --only-binary=:all: --require-hashes --find-links=/opt/wheels -r /opt/requirements.txt
WORKDIR /opt/prism
COPY app/ /opt/prism/
ENV HOME=/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENCV_FFMPEG_THREADS=1 OPENCV_IO_MAX_IMAGE_PIXELS=8294400
USER 65534:65534
ENTRYPOINT ["python", "-I", "-B", "/opt/prism/main.py"]
