FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.12.13 /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/app/.venv/bin:$PATH"
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project && useradd --create-home --uid 10001 portfolio
COPY server/ ./server/
COPY ["01_Anubhav_Mishra_Profile.md", "02_PreacherClan_Project (2).md", "03_AutoMark_Project.md", "./"]
USER portfolio
ENV APP_ENV=production PORT=8000
EXPOSE 8000
HEALTHCHECK --interval=30s --start-period=90s CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ['PORT']+'/health',timeout=3)"
CMD ["sh","-c","exec uvicorn server.main:app --host 0.0.0.0 --port $PORT --workers 1"]
