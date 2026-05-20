#!/bin/sh
# Usage: ./scripts/certbot_init.sh your.domain.tld you@youremail

DOMAIN=$1
EMAIL=$2
if [ -z "$DOMAIN" ] || [ -z "$EMAIL" ]; then
  echo "Usage: $0 domain.tld admin@example.com"
  exit 1
fi

# Ensure webroot exists
mkdir -p ./certbot_www

# Run certbot once to obtain certificates using webroot
docker-compose -f docker-compose.prod.yml run --rm --entrypoint "certbot certonly --webroot -w /var/www/certbot -d $DOMAIN --email $EMAIL --agree-tos --no-eff-email" certbot

# After obtaining certs, restart nginx to load them
docker-compose -f docker-compose.prod.yml up -d nginx

echo "Certificates requested. Check /etc/letsencrypt/live/$DOMAIN on the nginx container or host volume." 
