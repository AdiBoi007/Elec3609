# 🚀 PartTimeJob.in Production Deployment Guide

## 📋 Prerequisites

- Python 3.9+
- PostgreSQL 13+
- Redis 6+
- Node.js 16+ (for React build)
- Git

## 🗄️ Database Setup

### Option 1: PostgreSQL (Recommended)

```bash
# Install PostgreSQL
sudo apt-get install postgresql postgresql-contrib  # Ubuntu/Debian
brew install postgresql  # macOS

# Create database and user
sudo -u postgres psql
CREATE DATABASE parttimejob_db;
CREATE USER parttimejob_user WITH PASSWORD 'your-secure-password';
GRANT ALL PRIVILEGES ON DATABASE parttimejob_db TO parttimejob_user;
\q
```

### Option 2: SQLite (Simple deployment)

```bash
# No additional setup needed, Django will create the database
```

## 🔧 Environment Setup

1. **Copy environment template:**
```bash
cp env.production.example .env
```

2. **Edit `.env` file with your values:**
```bash
DJANGO_SECRET_KEY=your-super-secret-key-here
DB_PASSWORD=your-secure-database-password
EMAIL_HOST_PASSWORD=your-gmail-app-password
```

3. **Generate a secure secret key:**
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## 🚀 Quick Deployment

### Method 1: Automated Script

```bash
# Make script executable
chmod +x deploy.sh

# Run deployment
./deploy.sh
```

### Method 2: Manual Steps

```bash
# 1. Install dependencies
pip install -r requirements_production.txt

# 2. Build React frontend
cd frontend
npm install
npm run build
cd ..

# 3. Collect static files
python manage.py collectstatic --noinput --settings=campusjobs.settings_production

# 4. Run migrations
python manage.py migrate --settings=campusjobs.settings_production

# 5. Set up production data
python manage.py setup_production --settings=campusjobs.settings_production

# 6. Create logs directory
mkdir -p logs
touch logs/django.log
```

## 🌐 Starting the Application

### Development Mode
```bash
# Django server
python manage.py runserver --settings=campusjobs.settings_production

# WebSocket server (in another terminal)
daphne -p 8001 campusjobs.asgi_production:application --settings=campusjobs.settings_production
```

### Production Mode
```bash
# Django server with Gunicorn
gunicorn campusjobs.wsgi_production:application --bind 0.0.0.0:8000 --workers 4

# WebSocket server
daphne -p 8001 campusjobs.asgi_production:application --settings=campusjobs.settings_production
```

## 🐳 Docker Deployment

### Using Docker Compose

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Manual Docker

```bash
# Build image
docker build -t parttimejob .

# Run container
docker run -p 8000:8000 -e DJANGO_SETTINGS_MODULE=campusjobs.settings_production parttimejob
```

## 🔐 Default Credentials

**⚠️ IMPORTANT: Change these before going live!**

### Admin User
- Username: `admin`
- Password: `admin123456`

### Demo Users
- Student: `demo_student` / `demo123`
- Poster: `demo_poster` / `demo123`
- Moderator: `demo_moderator` / `demo123`

## 📧 Email Configuration

1. **Gmail Setup:**
   - Enable 2-factor authentication
   - Generate app password
   - Update `.env` file

2. **Other Providers:**
   - Update `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS` in `.env`
   - Configure SMTP credentials

## 🔒 Security Checklist

- [ ] Change default admin password
- [ ] Change demo user passwords
- [ ] Generate secure `DJANGO_SECRET_KEY`
- [ ] Use strong database passwords
- [ ] Enable HTTPS (SSL/TLS)
- [ ] Configure firewall rules
- [ ] Set up monitoring and logging
- [ ] Regular security updates

## 📊 Monitoring & Logging

- Logs are stored in `logs/django.log`
- Monitor application performance
- Set up error tracking (Sentry recommended)
- Database connection monitoring
- Redis connection monitoring

## 🚨 Troubleshooting

### Common Issues

1. **Database Connection Error:**
   - Check PostgreSQL is running
   - Verify database credentials
   - Check firewall settings

2. **Redis Connection Error:**
   - Start Redis server: `redis-server`
   - Check Redis configuration

3. **Static Files Not Loading:**
   - Run `python manage.py collectstatic`
   - Check `STATIC_ROOT` configuration

4. **WebSocket Not Working:**
   - Verify Redis is running
   - Check ASGI server configuration
   - Verify port 8001 is accessible

### Health Checks

```bash
# Check Django
curl http://localhost:8000/health/

# Check WebSocket
curl http://localhost:8001/

# Check database
python manage.py check --settings=campusjobs.settings_production
```

## 📞 Support

For deployment issues:
1. Check logs in `logs/django.log`
2. Verify environment variables
3. Test database connections
4. Check service status

## 🎯 Next Steps

1. **Domain & SSL:**
   - Point domain to your server
   - Install SSL certificate (Let's Encrypt)
   - Update `ALLOWED_HOSTS`

2. **Backup Strategy:**
   - Database backups
   - Media file backups
   - Configuration backups

3. **Scaling:**
   - Load balancer setup
   - Multiple application instances
   - CDN for static files

4. **Monitoring:**
   - Application performance monitoring
   - Server monitoring
   - Uptime monitoring
