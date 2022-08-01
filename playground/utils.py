import re
from urllib.parse import urlparse


def validate_url(url):
    """Validate if a string is a valid URL."""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False


def extract_domain(url):
    """Extract domain from URL."""
    try:
        return urlparse(url).netloc
    except:
        return ''


def sanitize_headers(headers):
    """Sanitize headers dictionary."""
    if not isinstance(headers, dict):
        return {}
    
    sanitized = {}
    for key, value in headers.items():
        if key and value:
            # Convert to string and strip whitespace
            clean_key = str(key).strip()
            clean_value = str(value).strip()
            
            # Basic header name validation
            if re.match(r'^[a-zA-Z0-9\-_]+$', clean_key):
                sanitized[clean_key] = clean_value
    
    return sanitized


def format_response_time(seconds):
    """Format response time in human readable format."""
    if seconds < 1:
        return f"{int(seconds * 1000)}ms"
    elif seconds < 60:
        return f"{seconds:.2f}s"
    else:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.1f}s"


def get_status_category(status_code):
    """Get HTTP status code category."""
    if not status_code:
        return 'unknown'
    
    if 100 <= status_code < 200:
        return 'informational'
    elif 200 <= status_code < 300:
        return 'success'
    elif 300 <= status_code < 400:
        return 'redirection'
    elif 400 <= status_code < 500:
        return 'client_error'
    elif 500 <= status_code < 600:
        return 'server_error'
    else:
        return 'unknown'


def parse_content_type(content_type_header):
    """Parse content-type header to extract MIME type."""
    if not content_type_header:
        return 'text/plain'
    
    # Extract main content type before semicolon
    main_type = content_type_header.split(';')[0].strip().lower()
    return main_type


def is_json_response(content_type):
    """Check if content type indicates JSON response."""
    json_types = [
        'application/json',
        'application/ld+json',
        'application/hal+json',
        'text/json'
    ]
    return any(json_type in content_type.lower() for json_type in json_types)


def truncate_text(text, max_length=100):
    """Truncate text to specified length with ellipsis."""
    if not text:
        return ''
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length-3] + '...'