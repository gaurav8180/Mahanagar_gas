# CNG Station Search System - Deployment Guide

This guide covers various hosting options for the CNG Station Search System.

## Table of Contents
1. [Local Hosting](#local-hosting)
2. [Cloud Hosting Options](#cloud-hosting-options)
3. [Docker Deployment](#docker-deployment)
4. [Production Considerations](#production-considerations)

---

## Local Hosting

### Quick Start
```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
python3 api_server.py
```

The server will be available at `http://localhost:8000`

### Running in Background
```bash
# Using nohup
nohup python3 api_server.py > server.log 2>&1 &

# Or using screen
screen -S cng_search
python3 api_server.py
# Press Ctrl+A then D to detach
```

---

## Cloud Hosting Options

### Option 1: Heroku (Easiest)

1. **Install Heroku CLI** (if not installed)
   ```bash
   # Visit https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Create Heroku App**
   ```bash
   heroku login
   heroku create cng-station-search
   ```

3. **Create Procfile**
   ```
   web: uvicorn api_server:app --host 0.0.0.0 --port $PORT
   ```

4. **Deploy**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   heroku git:remote -a cng-station-search
   git push heroku main
   ```

5. **Set Environment Variables** (if needed)
   ```bash
   heroku config:set PYTHONPATH=/app
   ```

---

### Option 2: DigitalOcean App Platform

1. **Create app.yaml**
   ```yaml
   name: cng-station-search
   services:
   - name: api
     source_dir: /
     github:
       repo: your-username/your-repo
       branch: main
     run_command: uvicorn api_server:app --host 0.0.0.0 --port 8080
     environment_slug: python
     instance_count: 1
     instance_size_slug: basic-xxs
   ```

2. **Deploy via DigitalOcean Dashboard**
   - Go to App Platform
   - Create new app
   - Connect GitHub repository
   - Configure build settings

---

### Option 3: AWS EC2

1. **Launch EC2 Instance**
   - Choose Ubuntu/Debian AMI
   - Security Group: Allow HTTP (80), HTTPS (443), Custom TCP (8000)

2. **SSH into Instance**
   ```bash
   ssh -i your-key.pem ubuntu@your-ec2-ip
   ```

3. **Install Dependencies**
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip nginx -y
   pip3 install -r requirements.txt
   ```

4. **Run with systemd** (see systemd service file below)

5. **Configure Nginx** (see nginx config below)

---

### Option 4: Google Cloud Run

1. **Create Dockerfile** (see Dockerfile below)

2. **Deploy**
   ```bash
   gcloud builds submit --tag gcr.io/PROJECT-ID/cng-search
   gcloud run deploy cng-search --image gcr.io/PROJECT-ID/cng-search --platform managed
   ```

---

### Option 5: Railway

1. **Install Railway CLI**
   ```bash
   npm i -g @railway/cli
   railway login
   ```

2. **Deploy**
   ```bash
   railway init
   railway up
   ```

---

## Docker Deployment

### Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build and Run
```bash
# Build image
docker build -t cng-station-search .

# Run container
docker run -d -p 8000:8000 --name cng-search cng-station-search

# Or with docker-compose (see docker-compose.yml below)
docker-compose up -d
```

---

## Production Considerations

### 1. Environment Variables

Create `.env` file:
```
CSV_FILE=ro_names_only.csv
HOST=0.0.0.0
PORT=8000
WORKERS=4
```

### 2. Production Server Configuration

Update `api_server.py` to use production settings:
```python
if __name__ == "__main__":
    import os
    workers = int(os.getenv("WORKERS", "4"))
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=int(os.getenv("PORT", "8000")),
        workers=workers
    )
```

### 3. Systemd Service (Linux)

Create `/etc/systemd/system/cng-search.service`:
```ini
[Unit]
Description=CNG Station Search API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/SCADA
Environment="PATH=/usr/bin:/usr/local/bin"
ExecStart=/usr/bin/python3 /path/to/SCADA/api_server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable cng-search
sudo systemctl start cng-search
sudo systemctl status cng-search
```

### 4. Nginx Reverse Proxy

Create `/etc/nginx/sites-available/cng-search`:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable:
```bash
sudo ln -s /etc/nginx/sites-available/cng-search /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 5. SSL with Let's Encrypt
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

---

## Quick Deployment Scripts

See `deploy.sh` for automated deployment script.

---

## Monitoring

### Health Check Endpoint
The API includes a health endpoint:
```bash
curl http://your-server:8000/health
```

### Logs
```bash
# Systemd logs
sudo journalctl -u cng-search -f

# Docker logs
docker logs -f cng-search
```

---

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 8000
sudo lsof -i :8000
# Kill process
sudo kill -9 <PID>
```

### Permission Issues
```bash
# Make scripts executable
chmod +x deploy.sh
chmod +x quick_start.sh
```

### Dependencies Issues
```bash
# Use virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

