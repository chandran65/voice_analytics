FROM python:3.11-slim AS base
RUN apt-get update -y && apt-get install wget gnupg unzip curl -y
RUN wget -qO- https://astral.sh/uv/install.sh | sh
WORKDIR /app
COPY pyproject.toml .
ENV PATH=$PATH:/root/.local/bin/:/app/.venv/bin/
ENV PYTHONPATH=/app/.venv/bin/python3

FROM base AS backend
RUN apt-get install libpq-dev postgresql-client gcc -y
RUN curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
RUN unzip awscliv2.zip
RUN ./aws/install && rm -r awscliv2.zip aws
RUN mkdir creds && aws s3 cp s3://capstocks-poc/creds/ creds/ --recursive
RUN uv sync --group backend
COPY . .
EXPOSE 8000
CMD ["/app/.venv/bin/python3", "-m", "uvicorn", "api.app:app", "--host", "0.0.0.0", "--port", "8000"]

FROM base AS ui
RUN apt-get update && \
    apt-get install -y gcc libpq-dev && \
    rm -rf /var/lib/apt/lists/*
RUN uv sync --group ui
COPY . .
EXPOSE 8501
CMD ["/app/.venv/bin/python3", "-m", "streamlit", "run", "ui/Dashboard.py", "--server.address", "0.0.0.0"]

FROM base AS migrations
RUN apt-get install libpq-dev postgresql-client gcc -y
RUN uv sync --group migrations
COPY . .
EXPOSE 5432
RUN chmod +x ./migration_update.sh
# CMD ["/app/.venv/bin/python3", "-m", "alembic", "upgrade", "head", "&&", "/app/.venv/bin/python3", "region_entries.py" ]
CMD [ "./migration_update.sh" ]