#!/bin/sh
# Simple certbot renew wrapper (alternatively rely on certbot service in docker-compose)

echo "Running certbot renew..."
docker-compose -f docker-compose.prod.yml run --rm --entrypoint "certbot renew --webroot -w /var/www/certbot --quiet" certbot

echo "Renewal complete." 
