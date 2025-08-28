#!/bin/bash

# Local Production Deployment Script for PartTimeJob.in
# This script runs your Django app locally and makes it accessible via tunnel

set -e

echo "🚀 Starting PartTimeJob.in Local Production Server..."

# Check if we're in the right directory
if [ ! -f "manage.py" ]; then
    echo "❌ Error: manage.py not found. Please run this script from the project root."
    exit 1
fi

# Create logs directory
mkdir -p logs

# Check if virtual environment is activated
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "⚠️  Warning: Virtual environment not activated. Activating now..."
    source venv/bin/activate
fi

# Install production dependencies if needed
echo "📦 Checking production dependencies..."
pip install -r requirements_production.txt

# Build React frontend
echo "🔨 Building React frontend..."
cd frontend
npm install
npm run build
cd ..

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

# Set environment for local testing
export USE_SQLITE=True

# Check if Redis is running (required for WebSocket)
echo "🔍 Checking Redis connection..."
if ! redis-cli ping > /dev/null 2>&1; then
    echo "⚠️  Warning: Redis is not running. Starting Redis..."
    brew services start redis
    sleep 3
fi

# Check if PostgreSQL is running
echo "🔍 Checking database connection..."
python manage.py check --settings=campusjobs.settings_production

echo "✅ Local production setup completed successfully!"
echo ""

# Start Django server in background
echo "🌐 Starting Django server on port 8000..."
python manage.py runserver 0.0.0.0:8000 --settings=campusjobs.settings_production &
DJANGO_PID=$!

# Start WebSocket server in background
echo "🔌 Starting WebSocket server on port 8001..."
daphne -p 8001 campusjobs.asgi_production:application --settings=campusjobs.settings_production &
DAPHNE_PID=$!

# Wait a moment for servers to start
sleep 5

# Start tunnel
echo "🌍 Starting Cloudflare tunnel..."
echo "📱 Your app will be accessible via the tunnel URL below"
echo "🔗 You can also access it locally at: http://localhost:8000"
echo ""

# Start tunnel in foreground (this will show the URL)
cloudflared tunnel --url http://localhost:8000

# Cleanup function
cleanup() {
    echo ""
    echo "🛑 Shutting down servers..."
    kill $DJANGO_PID 2>/dev/null || true
    kill $DAPHNE_PID 2>/dev/null || true
    echo "✅ Servers stopped"
    exit 0
}

# Set up signal handling
trap cleanup SIGINT SIGTERM

# Wait for user to stop
echo ""
echo "Press Ctrl+C to stop all servers"
wait
