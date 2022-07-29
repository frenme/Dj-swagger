# HTTP Playground Deployment Guide

## Docker Deployment

### Prerequisites
- Docker
- Docker Compose

### Quick Start

1. Clone the repository
2. Run with Docker Compose:

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database
- Redis cache
- Django web application
- Celery worker
- Celery beat scheduler

The application will be available at http://localhost:8000

Default admin credentials: `admin` / `admin123`

### Configuration

Environment variables:
- `DEBUG`: Enable debug mode (default: True)
- `SECRET_KEY`: Django secret key
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `CELERY_BROKER_URL`: Celery broker URL
- `SEED_DATA`: Create sample data on startup (default: false)

### Production Deployment

For production, update the following:

1. Set `DEBUG=False`
2. Use a strong `SECRET_KEY`
3. Configure proper database and Redis instances
4. Set up HTTPS/SSL
5. Configure static file serving
6. Set up monitoring and logging

### Management Commands

```bash
# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Seed sample data
docker-compose exec web python manage.py seed_data

# Cleanup old executions
docker-compose exec web python manage.py cleanup_executions --days 30

# Collect static files
docker-compose exec web python manage.py collectstatic
```

### Scaling

To scale the application:

```bash
# Scale web workers
docker-compose up -d --scale web=3

# Scale celery workers
docker-compose up -d --scale celery=2
```

### Monitoring

- Application logs: `docker-compose logs -f web`
- Celery logs: `docker-compose logs -f celery`
- Database logs: `docker-compose logs -f db`

### Backup

Database backup:
```bash
docker-compose exec db pg_dump -U postgres http_playground > backup.sql
```

Database restore:
```bash
docker-compose exec -T db psql -U postgres http_playground < backup.sql
```