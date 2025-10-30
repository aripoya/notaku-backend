#!/bin/bash

# ============================================================================
# Notaku Backend - Complete Setup Script
# ============================================================================
# This script creates the complete backend project structure
# Run: bash setup-notaku.sh
# ============================================================================

echo "🚀 Notaku Backend - Complete Setup"
echo "===================================="
echo ""

# Create directory structure
echo "📁 Creating directory structure..."
mkdir -p app/{auth,receipts,storage,utils}
mkdir -p alembic/versions
mkdir -p scripts tests logs docs

# Create __init__.py files
touch app/__init__.py
touch app/auth/__init__.py
touch app/receipts/__init__.py
touch app/storage/__init__.py
touch app/utils/__init__.py

echo "✅ Directory structure created"
echo ""

# ============================================================================
# CREATE ALL FILES
# ============================================================================

echo "📝 Creating configuration files..."

# .gitignore
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Environment
.env
.env.local
.env.*.local

# IDE
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store

# Logs
logs/
*.log

# Database
*.db
*.sqlite
*.sqlite3

# Testing
.pytest_cache/
.coverage
htmlcov/

# Docker
.dockerignore

# Alembic
alembic/versions/*.pyc
EOF

# requirements.txt
cat > requirements.txt << 'EOF'
# FastAPI Core
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6

# Database
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
alembic==1.12.1

# Authentication & Security
pydantic==2.5.0
pydantic-settings==2.1.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-dotenv==1.0.0

# File Storage
boto3==1.34.0
pillow==10.1.0

# HTTP Client
httpx==0.25.2

# Utilities
python-dateutil==2.8.2

# Production
gunicorn==21.2.0

# Development
pytest==7.4.3
pytest-asyncio==0.21.1
EOF

# .env.example
cat > .env.example << 'EOF'
# Database - UPDATE WITH YOUR CREDENTIALS!
DATABASE_URL=postgresql://notaku_user:your_password@localhost:5432/notaku_production

# JWT Authentication - GENERATE NEW SECRET KEY!
SECRET_KEY=GENERATE_WITH_openssl_rand_hex_32
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# AWS S3 / MinIO - UPDATE WITH YOUR CREDENTIALS!
AWS_ACCESS_KEY_ID=your_minio_access_key
AWS_SECRET_ACCESS_KEY=your_minio_secret_key
S3_BUCKET=notaku-receipts
S3_REGION=us-east-1
S3_ENDPOINT_URL=http://localhost:9000

# External Services
RAG_SERVICE_URL=https://api.notaku.cloud
INTEGRATION_SERVICE_URL=https://upload.notaku.cloud
COMPRESSION_SERVICE_URL=https://compress.notaku.cloud

# CORS
ALLOWED_ORIGINS=https://www.notaku.cloud,https://notaku.cloud,http://localhost:3000

# Application
APP_NAME=Notaku Backend
DEBUG=False
API_V1_PREFIX=/api/v1
EOF

# Dockerfile
cat > Dockerfile << 'EOF'
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN useradd -m -u 1000 notaku && chown -R notaku:notaku /app
USER notaku

EXPOSE 8000

CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
EOF

# docker-compose.yml
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  backend:
    build: .
    container_name: notaku_backend
    restart: unless-stopped
    ports:
      - "127.0.0.1:8001:8000"
    env_file:
      - .env
    network_mode: host
    volumes:
      - ./logs:/app/logs
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
EOF

# alembic.ini
cat > alembic.ini << 'EOF'
[alembic]
script_location = alembic
prepend_sys_path = .
sqlalchemy.url = 

[post_write_hooks]

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
EOF

# README.md
cat > README.md << 'EOF'
# 🏗️ Notaku Backend API

Backend API untuk platform Notaku - AI-powered expense tracking application.

## 🚀 Quick Start

### Setup with Docker

```bash
# 1. Clone repository
git clone https://github.com/YOUR-USERNAME/notaku-backend.git
cd notaku-backend

# 2. Configure environment
cp .env.example .env
nano .env  # Edit with your credentials

# 3. Start backend
docker-compose up -d

# 4. Check health
curl http://localhost:8001/health
```

### Access API

- **API Docs:** http://localhost:8001/docs
- **Health Check:** http://localhost:8001/health

## 📡 API Endpoints

- `POST /api/v1/auth/register` - Register user
- `POST /api/v1/auth/login` - Login user
- `POST /api/v1/receipts` - Create receipt
- `GET /api/v1/receipts` - List receipts

## 🗄️ Database Setup

```bash
# Create database
createdb notaku_production

# Run migrations
docker-compose run --rm backend alembic upgrade head
```

## 🔧 Development

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## 📚 Documentation

See `docs/` folder for complete documentation.

**Made with ❤️ for Notaku Platform**
EOF

# PYTHON_FILES_TODO.md
cat > PYTHON_FILES_TODO.md << 'EOF'
# 📝 TODO: Add Python Source Files

This script created the project structure. Now you need to add Python files.

## Required Files (15 files)

Copy these from Claude artifacts:

### Core (3 files)
- [ ] app/config.py - "app/config.py - Configuration"
- [ ] app/database.py - "app/database.py - Database Connection"
- [ ] app/main.py - "app/main.py - FastAPI Application"

### Auth Module (4 files)
- [ ] app/auth/models.py - "app/auth/models.py - User Model"
- [ ] app/auth/schemas.py - "app/auth/schemas.py - Auth Schemas"
- [ ] app/auth/utils.py - "app/auth/utils.py - Auth Utilities"
- [ ] app/auth/routes.py - "app/auth/routes.py - Auth Endpoints"

### Receipts Module (4 files)
- [ ] app/receipts/models.py - "app/receipts/models.py - Receipt Models"
- [ ] app/receipts/schemas.py - "app/receipts/schemas.py - Receipt Schemas"
- [ ] app/receipts/routes.py - "app/receipts/routes.py - Receipt Endpoints"
- [ ] app/receipts/utils.py - "app/receipts/utils.py - Receipt Utilities"

### Storage (1 file)
- [ ] app/storage/s3.py - "app/storage/s3.py - File Storage"

### Alembic (1 file)
- [ ] alembic/env.py - "alembic/env.py - Alembic Environment"

### Scripts (1 file)
- [ ] scripts/init_minio.py - "scripts/init_minio.py - MinIO Bucket Setup"

### Tests (1 file)
- [ ] tests/test_auth.py - "tests/test_auth.py - Authentication Tests"

## How to Copy

For each file:
1. Ask Claude: "Can you show me the artifact for app/config.py?"
2. Copy the content
3. Create file: `nano app/config.py`
4. Paste and save

Or use VS Code for easier editing:
```bash
code .
```
EOF

echo "✅ Configuration files created"
echo ""
echo "=========================================="
echo "✅ Project structure created!"
echo "=========================================="
echo ""
echo "📁 Location: $(pwd)"
echo ""
echo "⚠️  IMPORTANT: Python source files not included!"
echo ""
echo "📋 Next steps:"
echo "   1. Read PYTHON_FILES_TODO.md for list of files needed"
echo "   2. Copy 15 Python files from Claude artifacts"
echo "   3. git init && git add . && git commit -m 'Initial commit'"
echo "   4. Push to GitHub"
echo "   5. Clone on R630 server"
echo ""
echo "💡 TIP: Ask Claude to show you each artifact one by one!"
echo ""
