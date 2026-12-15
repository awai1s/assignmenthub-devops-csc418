
# Base Python image
FROM python:3.12-slim

# Prevent Python from writing unnecessary bytecode
ENV PYTHONDONTWRITEBYTECODE=1

# Show Python logs immediately
ENV PYTHONUNBUFFERED=1

# Container working directory
WORKDIR /app

# Copy dependency file
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Flask port
EXPOSE 5000

# Start application
CMD ["python", "app.py"]
