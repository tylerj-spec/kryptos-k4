# P35 solver runtime. The base tag is resolved to a digest by the synthetic demonstration run and recorded in its
# LAUNCH_RECEIPT.json; the adopted registration must replace this tag with that exact digest before any target run.
FROM python@sha256:239247b4474bd06f64928957080b8b3f0e6b889288c1d1c9cbe77ad489628254
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --require-hashes -r /tmp/requirements.txt && rm /tmp/requirements.txt \
    && python3 -c "import numpy, sys; print(sys.version.split()[0], numpy.__version__)"
ENV PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
