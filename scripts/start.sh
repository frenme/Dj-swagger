#!/bin/bash

echo "Starting HTTP Playground..."

# Wait for database
echo "Waiting for database..."
while ! nc -z db 5432; do
  sleep 0.1
done
echo "Database is ready!"

# Run migrations
echo "Running migrations..."
python manage.py migrate

# Create superuser if it doesn't exist
echo "Creating superuser..."
python manage.py shell -c "
from django.contrib.auth.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Superuser created: admin/admin123')
else:
    print('Superuser already exists')
"

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Seed data if requested
if [ "$SEED_DATA" = "true" ]; then
    echo "Seeding database with sample data..."
    python manage.py seed_data --users 2 --collections 3 --requests 5
fi

echo "Starting Django server..."
exec "$@"