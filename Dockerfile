FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml .
COPY daily_summary_agent/ ./daily_summary_agent/

RUN pip install --no-cache-dir .

CMD ["daily-summary-agent", "start"]
