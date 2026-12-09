# Multi-stage Dockerfile for SafeLink
# ------------------------------------------------
# Stage 1: Build the backend
# ------------------------------------------------
FROM python:3.11-slim AS backend

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Create a non-root user
RUN useradd -m -u 1000 appuser
USER appuser

# Copy backend requirements and install
COPY --chown=appuser backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source code
COPY --chown=appuser backend/app ./app

# ------------------------------------------------
# Stage 2: Build the frontend
# ------------------------------------------------
FROM node:20-alpine AS frontend

WORKDIR /app

# Copy frontend package files
COPY --chown=appuser frontend/package.json frontend/package-lock.json* ./
RUN npm ci

# Copy frontend source and build
COPY --chown=appuser frontend/vite.config.ts ./
COPY --chown=appuser frontend/src ./src
RUN npm run build

# ------------------------------------------------
# Stage 3: Final image
# ------------------------------------------------
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install only runtime dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Create app user
RUN useradd -m -u 1000 appuser
USER appuser

# Copy built backend
COPY --from=backend /app ./app

# Copy built frontend from the frontend stage
COPY --from=frontend /app/dist ./dist
COPY --from=frontend /app/node_modules ./node_modules
COPY --from=frontend /app/vite.config.ts ./

# Expose ports
# - Port 8001: FastAPI backend
EXPOSE 8001

# Start the FastAPI application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]