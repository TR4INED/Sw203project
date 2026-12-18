# Smart Health and Fitness Tracker - the phase 5 delivery image.
#
# Build:  docker build -t sw203-health-tracker .
# Run:    docker run -d --name health-tracker -p 5000:5000 \
#             -e SECRET_KEY="<a real secret>" -v health-data:/data sw203-health-tracker
#
# The application is a factory (src/app.py: create_app), so gunicorn calls it by name
# instead of importing a module-level `app`. That is the command ARCHITECTURE.md documents
# for the container, and the same one the EC2 box uses.

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    APP_CONFIG=production \
    DATA_DIR=/data \
    PORT=5000

WORKDIR /app

# Dependencies first, so a code change does not reinstall them. The project's own file is
# used as it stands; gunicorn is the server the container runs, and it is not in that file.
COPY deployment/requirements.txt deployment/requirements.txt
RUN pip install --no-cache-dir -r deployment/requirements.txt "gunicorn>=22.0,<24.0"

COPY . .

# The application writes its CSV store into DATA_DIR, so that folder has to exist and be
# writable by the user the container runs as. /data is a volume: the data survives a
# restart or a new container, and it is never baked into the image.
RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /data \
    && chown -R appuser:appuser /app /data
VOLUME ["/data"]

# Nothing runs as root.
USER appuser

EXPOSE 5000

# The application has no /healthz route, so the check asks for the login page, which answers
# 200 to anyone. It uses the standard library, so the image needs no curl or wget.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import sys, urllib.request; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/login', timeout=3).status == 200 else 1)"

# SECRET_KEY must be supplied at run time: the production configuration refuses to start
# with the development default. See .env.example.
CMD ["gunicorn", "--chdir", "src", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "app:create_app()"]
