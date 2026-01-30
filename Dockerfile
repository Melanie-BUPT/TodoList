# Development environment for Python tkinter application
FROM python:3.11-slim

# Install system dependencies for tkinter
RUN apt-get update && apt-get install -y \
    python3-tk \
    x11-apps \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Set display for X11 (GUI applications)
ENV DISPLAY=:0

# Default to bash shell for development
CMD ["/bin/bash"]