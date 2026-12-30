FROM python:3.15.3-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    REPORT_DIR=/data/security-reports \
    PORT=8080

WORKDIR /opt/security-dashboard

COPY pyproject.toml ./
COPY app ./app
COPY conda/python_fixes.py /opt/python_fixes.py
COPY scripts ./scripts
COPY lockfiles ./lockfiles
COPY security-reports /data/security-reports

RUN apt-get update && apt-get install -y --no-install-recommends libseccomp2 \
    && rm -rf /var/lib/apt/lists/* \
    && IMAGE_BUILD=1 python -I /opt/python_fixes.py \
    && pip install --no-cache-dir --upgrade pip setuptools wheel \
    && pip install --no-cache-dir . \
    && useradd --create-home --shell /usr/sbin/nologin appuser \
    && chgrp appuser /usr/local/lib/python3.15/ssl.py /usr/local/lib/python3.15/http/client.py \
    && chmod 640 /usr/local/lib/python3.15/ssl.py /usr/local/lib/python3.15/http/client.py \
    && chmod 600 /usr/local/lib/python*/lib-dynload/_sqlite3*.so

ENV DASHBOARD_SECCOMP=1 DASHBOARD_BIND=0.0.0.0
USER appuser
RUN python -c "from app.runtime_guard import restrict_server; restrict_server()"
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/api/health', timeout=3)" || exit 1

CMD ["python", "-m", "app.server"]
