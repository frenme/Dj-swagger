# HTTP Playground API Documentation

## Overview

HTTP Playground is a Django-based platform for managing and executing HTTP requests, similar to Postman but as a web application.

## Features

- **Collections Management**: Organize HTTP requests into collections
- **Request Execution**: Execute HTTP requests with custom headers, parameters, and body
- **History Tracking**: Keep track of all request executions with response data
- **Async Execution**: Support for asynchronous request execution using Celery
- **Statistics**: Collection-level statistics and analytics
- **Authentication**: User-based access control
- **Swagger Documentation**: Auto-generated API documentation
- **Tags & Categories**: Organize requests with tags and categories

## API Endpoints

### Collections
- `GET /api/v1/collections/` - List collections
- `POST /api/v1/collections/` - Create collection
- `GET /api/v1/collections/{id}/` - Get collection details
- `PUT /api/v1/collections/{id}/` - Update collection
- `DELETE /api/v1/collections/{id}/` - Delete collection
- `GET /api/v1/collections/{id}/requests/` - List collection requests
- `POST /api/v1/collections/{id}/duplicate/` - Duplicate collection
- `GET /api/v1/collections/{id}/stats/` - Get collection statistics

### Requests
- `GET /api/v1/requests/` - List requests
- `POST /api/v1/requests/` - Create request
- `GET /api/v1/requests/{id}/` - Get request details
- `PUT /api/v1/requests/{id}/` - Update request
- `DELETE /api/v1/requests/{id}/` - Delete request
- `POST /api/v1/requests/{id}/execute/` - Execute request
- `GET /api/v1/requests/{id}/history/` - Get request execution history
- `POST /api/v1/requests/{id}/duplicate/` - Duplicate request

### Executions
- `GET /api/v1/executions/` - List executions
- `POST /api/v1/executions/` - Create execution
- `GET /api/v1/executions/{id}/` - Get execution details
- `DELETE /api/v1/executions/{id}/` - Delete execution

### Categories
- `GET /api/v1/categories/` - List categories
- `POST /api/v1/categories/` - Create category
- `GET /api/v1/categories/{id}/` - Get category details
- `PUT /api/v1/categories/{id}/` - Update category
- `DELETE /api/v1/categories/{id}/` - Delete category

### Users
- `GET /api/v1/users/` - List users
- `GET /api/v1/users/{id}/` - Get user details
- `GET /api/v1/users/me/` - Get current user

## Request Execution

### Synchronous Execution
```json
POST /api/v1/requests/{id}/execute/
{
    "headers": {"Content-Type": "application/json"},
    "query_params": {"param1": "value1"},
    "body": "{\"key\": \"value\"}",
    "timeout": 30
}
```

### Asynchronous Execution
```json
POST /api/v1/requests/{id}/execute/
{
    "async": true,
    "headers": {"Content-Type": "application/json"},
    "query_params": {"param1": "value1"},
    "body": "{\"key\": \"value\"}",
    "timeout": 30
}
```

## Authentication

The API uses session-based authentication. Users must log in through the web interface or API authentication endpoints.

## Pagination

All list endpoints support pagination with the following parameters:
- `page`: Page number
- `page_size`: Number of items per page (max 100)

## Filtering and Search

Most list endpoints support filtering and search:
- `search`: Search in name, description, and other relevant fields
- `ordering`: Sort by fields (prefix with `-` for descending order)
- Various field-specific filters (see Swagger docs for details)

## Error Handling

The API returns standard HTTP status codes:
- `200`: Success
- `201`: Created
- `400`: Bad Request
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found
- `500`: Internal Server Error

Error responses include a JSON object with error details.