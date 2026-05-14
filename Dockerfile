FROM python:3.11-slim

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Create a non-root user for security compliance
RUN adduser --disabled-password --gecos "" mcpuser

WORKDIR /app

# Install dependencies first to leverage Docker layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY config.py mcp_tools.py server.py ./

# Transfer ownership to the non-root user and switch user context
RUN chown -R mcpuser:mcpuser /app
USER mcpuser

# Expose the port Cloud Run expects
EXPOSE 8080

# Execute the Python script directly to inherit the dynamic port and proxy logic
CMD ["python", "server.py"]