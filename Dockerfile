# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container at /app
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
# We use --no-cache-dir to reduce image size
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt
# Copy the rest of the application's code into the container at /app

# 預先下載 HuggingFace 模型
RUN python -c "from huggingface_hub import snapshot_download; \
    snapshot_download(repo_id='BAAI/bge-m3', cache_dir='/app/models'); \
    snapshot_download(repo_id='BAAI/bge-reranker-v2-m3', cache_dir='/app/models')"

# 設定 HuggingFace 快取目錄
ENV HF_HOME=/app/models
ENV TRANSFORMERS_CACHE=/app/models


COPY . .

# Expose the port the app runs on
EXPOSE 8000

# Define the command to run the application
# The host 0.0.0.0 makes the server accessible from outside the container
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
