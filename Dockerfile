FROM python:3.12-slim
WORKDIR /app
COPY . .
ENV PORT=8000 HOST=0.0.0.0 DATABASE_PATH=/data/cluck_crust.db
RUN mkdir -p /data
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8000/api/health')"
CMD ["python", "backend/run.py"]
