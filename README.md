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
