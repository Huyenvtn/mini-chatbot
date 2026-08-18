FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY scrape/ scrape/
COPY upload/ upload/
COPY main.py .

CMD ["python", "main.py"]
