# Cloud Security Capstone

This repository contains my Cloud Security and DevOps capstone project.

## Projects Included:
1. *Docker Web App:* A custom Nginx container serving a static HTML page.
2. *Python Security Audit:* A Python script using Boto3 to scan AWS for public S3 buckets, open SSH ports, and stopped EC2 instances.

## How to Run the Docker App:
```bash
sudo docker build -t secure-naira-app .
sudo docker run -d -p 8080:80 secure-naira-app
