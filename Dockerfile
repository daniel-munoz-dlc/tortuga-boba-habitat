FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY config.toml .

CMD ["python", "-m", "src.telemetria.descarga_muestra"]
