FROM python:3.15.3-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    REPORT_DIR=/data/security-reports \
    PORT=8080

WORKDIR /opt/security-dashboard

COPY pyproject.toml ./
COPY app ./app
COPY scripts ./scripts
COPY lockfiles ./lockfiles
COPY security-reports /data/security-reports

RUN pip install --no-cache-dir --upgrade pip setuptools wheel \
    && pip install --no-cache-dir . \
    && useradd --create-home --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /opt/security-dashboard /data

USER appuser
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/api/health', timeout=3)" || exit 1

CMD ["python", "-m", "app.server"]
