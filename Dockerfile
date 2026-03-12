FROM python:3.11-slim

# 1. Set Timezone (Crucial for accurate Cry Log timestamps)
ENV TZ=Asia/Dhaka
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# Prevent Python from writing .pyc files and keep stdout unbuffered for logs
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# 2. Install minimal system dependencies required for database drivers
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 3. --- DEPENDENCY CACHING LAYER ---
# We copy ONLY the requirements file first. Docker caches this step!
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. --- APPLICATION LAYER ---
# Now copy the rest of your code. Changes to code won't trigger pip install again.
COPY . .

# 5. Security: Run as a non-root user
RUN addgroup --system appgroup && adduser --system --group appuser \
    && chown -R appuser:appgroup /app

USER appuser

EXPOSE 8000

# 6. Start the server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]