#!/bin/bash

# Setup permanent tunnel for parttimejob.in
# This creates a more stable tunnel connection

echo "🌐 Setting up permanent tunnel for parttimejob.in..."

# Check if cloudflared is installed
if ! command -v cloudflared &> /dev/null; then
    echo "❌ cloudflared not found. Installing..."
    brew install cloudflared
fi

# Create tunnel configuration
echo "📝 Creating tunnel configuration..."
mkdir -p ~/.cloudflared

cat > ~/.cloudflared/config.yml << EOF
tunnel: parttimejob-in
credentials-file: ~/.cloudflared/parttimejob-in.json

ingress:
  - hostname: parttimejob.in
    service: http://localhost:8000
  - hostname: www.parttimejob.in
    service: http://localhost:8000
  - service: http_status:404
EOF

echo "✅ Tunnel configuration created at ~/.cloudflared/config.yml"
echo ""
echo "🔑 Next steps:"
echo "1. Run: cloudflared tunnel login"
echo "2. Run: cloudflared tunnel create parttimejob-in"
echo "3. Run: cloudflared tunnel route dns parttimejob-in parttimejob.in"
echo "4. Run: cloudflared tunnel route dns parttimejob-in www.parttimejob.in"
echo "5. Run: cloudflared tunnel run parttimejob-in"
echo ""
echo "📚 Full instructions: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/tunnel-guide/local/"
