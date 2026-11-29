# 1. Start from a lightweight Linux machine that has Python installed
FROM python:3.12-slim

# 2. Install system dependencies (including Docker, so the worker can spawn other contianers)
RUN apt-get update && apt-get install -y \
    git \
    curl \
    docker.io \
    && rm -rf /var/lib/apt/lists/*

# 3. Set the working directory inside the container
WORKDIR /app

# 4. Copy requirements and install them (this caches the layer so future builds are fast)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the rest of your project code into the container
COPY . .

# 6. Tell Docker what command to run when the container starts
CMD ["prefect", "worker", "start", "--pool", "olist-docker-pool"]
