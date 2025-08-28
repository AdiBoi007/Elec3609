#!/bin/bash

# Production Deployment Script for PartTimeJob.in
# Run this script to deploy the application

set -e  # Exit on any error

echo "🚀 Starting production deployment..."

# Check if we're in the right directory
if [ ! -f "manage.py" ]; then
    echo "❌ Error: manage.py not found. Please run this script from the project root."
    exit 1
fi

# Create logs directory
mkdir -p logs

# Install production dependencies
echo "📦 Installing production dependencies..."
pip install -r requirements_production.txt

# Collect static files
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput --settings=campusjobs.settings_production

# Run database migrations
echo "🗄️ Running database migrations..."
python manage.py migrate --settings=campusjobs.settings_production

# Set up production environment
echo "⚙️ Setting up production environment..."
python manage.py setup_production --settings=campusjobs.settings_production

# Create logs directory and set permissions
echo "📝 Setting up logging..."
mkdir -p logs
touch logs/django.log
chmod 755 logs
chmod 644 logs/django.log

# Check if Redis is running (required for WebSocket)
echo "🔍 Checking Redis connection..."
if ! redis-cli ping > /dev/null 2>&1; then
    echo "⚠️  Warning: Redis is not running. WebSocket functionality will not work."
    echo "   Start Redis with: redis-server"
fi

# Check if PostgreSQL is running
echo "🔍 Checking database connection..."
python manage.py check --settings=campusjobs.settings_production

echo "✅ Production deployment completed successfully!"
echo ""
echo "🌐 To start the application:"
echo "   Django: gunicorn campusjobs.wsgi_production:application --bind 0.0.0.0:8000"
echo "   WebSocket: daphne -p 8001 campusjobs.asgi_production:application"
echo ""
echo "🔐 Default admin credentials:"
echo "   Username: admin"
echo "   Password: admin123456"
echo "   ⚠️  CHANGE THESE BEFORE GOING LIVE!"
echo ""
echo "👥 Demo user credentials:"
echo "   Student: demo_student / demo123"
echo "   Poster: demo_poster / demo123"
echo "   Moderator: demo_moderator / demo123"
echo ""
echo "📧 Configure email settings in .env file"
echo "🔒 Enable HTTPS and update security settings when ready"
