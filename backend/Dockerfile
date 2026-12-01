
FROM python:3.13-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY mcp_custom ./mcp_custom
COPY tools ./tools
COPY api ./api

EXPOSE 8080

CMD ["python", "-m", "mcp_custom.server"]
