FROM python:3.11-slim

# make is not in the slim image, but the pipeline runs through it
RUN apt-get update && apt-get install -y --no-install-recommends make \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy dependency metadata first so Docker caches the install layer
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

# Copy the rest of the project
COPY . .

CMD ["make", "all"]