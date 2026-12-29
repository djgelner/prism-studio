FROM python:3.12-slim-trixie@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
WORKDIR /app
COPY requirements.txt /app/
RUN --network=none --mount=type=bind,source=wheels,target=/wheels,readonly \
    python -m pip --isolated install --disable-pip-version-check --no-cache-dir --no-compile --no-index --only-binary=:all: --find-links=/wheels --require-hashes -r requirements.txt && \
    python -m pip --isolated check
COPY --chmod=0444 vendor.py task.py LICENSE sources.json /app/
ARG SOURCE_SHA
ARG PRISM_SHA
LABEL org.opencontainers.image.revision="$SOURCE_SHA" org.prism.sources="$PRISM_SHA"
USER 65532:65532
ENTRYPOINT ["/usr/bin/env","-i","HOME=/tmp","PATH=/usr/local/bin:/usr/bin:/bin","OMP_NUM_THREADS=1","OPENBLAS_NUM_THREADS=1","MKL_NUM_THREADS=1","HF_HUB_OFFLINE=1","/usr/local/bin/python","-EsB","/app/task.py"]
