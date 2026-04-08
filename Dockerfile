FROM python:3.9-slim

WORKDIR /app

# Install dependencies directly
RUN pip install --no-cache-dir openenv-core openai huggingface_hub

# Copy everything into the container
COPY . .

# Run the inference script
CMD ["python", "-u", "inference.py"]