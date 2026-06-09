FROM python:3.13-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpcap-dev iproute2 iptables nmap && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONPATH=/app

CMD ["python", "-m", "engine.main"]
