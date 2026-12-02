# -----------------------------------------------------------------------------
# Dockerfile Persiapan Tes Use Case Data Engineer - BPKD DKI Jakarta
# Stack: Python 3.12, uv, Git, Docker CLI, PostgreSQL client
# -----------------------------------------------------------------------------

FROM python:3.12-slim-bookworm

# Mencegah pembuatan file .pyc dan memastikan output log instan
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DEBIAN_FRONTEND=noninteractive

# Install dependensi sistem: Git, cURL, build tools, PostgreSQL client, Docker CLI
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    ca-certificates \
    build-essential \
    libpq-dev \
    postgresql-client \
    docker.io \
    && rm -rf /var/lib/apt/lists/*

# Install uv (Package manager super cepat dari Astral)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set working directory
WORKDIR /app

# Tambahkan baris ini agar dependensi otomatis terpasang permanen di dalam Image Library python depend permanen (pandas, polars, psycopg2-binary, sqlalchemy, "psycopg[binary]", pyarrow)
RUN uv pip install --system pandas polars psycopg2-binary sqlalchemy "psycopg[binary]" pyarrow

# Copy seluruh project ke container
COPY . /app

# Default command: interactive bash shell
CMD ["bash"]
