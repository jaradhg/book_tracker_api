FROM python:3.13-slim

WORKDIR /app

# Patch OS-level vulnerabilities.
RUN apt-get update && \
    apt-get upgrade -y && \
    rm -rf /var/lib/abt/lists/*

# Patch base Python packaging tools.
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Copy and install requirements.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the app into the container.
COPY . .

# Switch to non-root user.
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

# Start the server when the container launches.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
