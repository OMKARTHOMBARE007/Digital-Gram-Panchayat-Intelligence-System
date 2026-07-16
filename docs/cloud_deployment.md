# DGPIS Production Cloud Deployment Architecture

This document details the cloud deployment plan, scaling strategy, containerization configurations, and server provisioning parameters for launching the **Digital Gram Panchayat Intelligence System (DGPIS)** in a production environment (such as AWS or Azure).

---

## 1. AWS Cloud Deployment Topology

For stable, scalable real-world execution across 250,000 Indian Gram Panchayats, the system utilizes a high-availability architecture on Amazon Web Services (AWS).

```text
               [DNS Routing: AWS Route 53]
                            │
                            ▼
          [Content Delivery Network: CloudFront]
                            │
                            ▼
               [Load Balancer: AWS ALB]
              /            │             \
             ▼             ▼             ▼
       [Beanstalk EC2] [Beanstalk EC2] [Beanstalk EC2]  ◄── Auto-Scaled Flask Apps
             │             │             │
             ├─────────────┴─────────────┼──────────────┐
             ▼                           ▼              ▼
     [Amazon S3 Bucket]          [Amazon RDS MySQL]  [AWS Lambda / SageMaker]
   (CCTV Upload Frames)       (Master-Replica DB)   (YOLOv8 CCTV Runs CPU/GPU)
```

### 1.1 Server Components Specification
1. **Application Hosting**: **AWS Elastic Beanstalk** (Python 3.10 runtime environment). Provisions EC2 instances automatically.
2. **Database Engine**: **Amazon RDS (MySQL 8.0)**. Configured with Multi-AZ deployment (Automatic replication for failover support).
3. **File Storage**: **Amazon S3**. Stores uploaded citizen complaint pictures and analyzed CCTV frames.
4. **Machine Learning Model Endpoint**: **AWS SageMaker Serverless Endpoints**. Serves YOLOv8 frames classification and XGBoost class outputs. This reduces compute overheads by executing ML tasks outside the primary web server thread.
5. **Content Delivery Network (CDN)**: **Amazon CloudFront**. Caches static scripts, CSS files, and Leaflet assets to reduce latency in rural environments with poor internet coverage.

---

## 2. Containerization (Docker Configuration)

To ensure consistency between local development and production environments, the system can be built as a Docker container.

### 2.1 Dockerfile (`Dockerfile`)
```dockerfile
FROM python:3.10-slim

# Set environment paths
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Install system dependencies for OpenCV and SQLite
RUN apt-get update && apt-get install -y \
    build-essential \
    libgl1-mesa-glx \
    libglib2.0-0 \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# Install python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose server port
EXPOSE 5000

# Run Flask server
CMD ["python", "run.py"]
```

---

## 3. Auto-Scaling and Load Balancing Parameters

The AWS Auto Scaling Group is configured with these triggers to handle surge traffic during emergency alerts or scheme launches:
1. **Trigger metric**: Average CPU Utilization.
2. **Scale-out Threshold**: If CPU utilization exceeds **70%** for 3 consecutive minutes, spin up a new EC2 instance (Maximum limit: 10 instances).
3. **Scale-in Threshold**: If CPU utilization drops below **30%** for 10 minutes, terminate one EC2 instance (Minimum limit: 2 instances).
4. **Health Check**: ALB performs an HTTP GET request to `/` every 30 seconds. If an instance fails 3 consecutive checks, it is replaced.
