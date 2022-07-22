// Global app utilities
window.HttpPlayground = {
    // API base URL
    apiBaseUrl: '/api/v1',
    
    // CSRF token for Django
    csrfToken: $('[name=csrfmiddlewaretoken]').val() || '',
    
    // Initialize CSRF for AJAX requests
    init: function() {
        $.ajaxSetup({
            beforeSend: function(xhr, settings) {
                if (!this.crossDomain && !HttpPlayground.csrfSafeMethod(settings.type)) {
                    xhr.setRequestHeader("X-CSRFToken", HttpPlayground.getCookie('csrftoken'));
                }
            }
        });
    },
    
    // Check if HTTP method is CSRF safe
    csrfSafeMethod: function(method) {
        return (/^(GET|HEAD|OPTIONS|TRACE)$/.test(method));
    },
    
    // Get cookie value by name
    getCookie: function(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    },
    
    // Show floating alert
    showAlert: function(message, type = 'info', duration = 5000) {
        const alertId = 'alert-' + Date.now();
        const alertHtml = `
            <div class="alert alert-${type} alert-dismissible fade show alert-floating" id="${alertId}" role="alert">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        
        $('body').append(alertHtml);
        
        if (duration > 0) {
            setTimeout(() => {
                $(`#${alertId}`).alert('close');
            }, duration);
        }
    },
    
    // Format date
    formatDate: function(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
    },
    
    // Format relative time
    formatRelativeTime: function(dateString) {
        const date = new Date(dateString);
        const now = new Date();
        const diffMs = now - date;
        const diffMins = Math.floor(diffMs / 60000);
        const diffHours = Math.floor(diffMs / 3600000);
        const diffDays = Math.floor(diffMs / 86400000);
        
        if (diffMins < 1) return 'Just now';
        if (diffMins < 60) return `${diffMins} minute${diffMins > 1 ? 's' : ''} ago`;
        if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
        if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;
        
        return date.toLocaleDateString();
    },
    
    // Format file size
    formatBytes: function(bytes, decimals = 2) {
        if (bytes === 0) return '0 Bytes';
        
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        
        return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    },
    
    // Get HTTP method badge class
    getMethodClass: function(method) {
        const classes = {
            'GET': 'success',
            'POST': 'primary',
            'PUT': 'warning',
            'DELETE': 'danger',
            'PATCH': 'info',
            'HEAD': 'secondary',
            'OPTIONS': 'dark'
        };
        return classes[method] || 'secondary';
    },
    
    // Get status code class
    getStatusClass: function(statusCode) {
        if (!statusCode) return 'secondary';
        
        if (statusCode >= 200 && statusCode < 300) return 'success';
        if (statusCode >= 300 && statusCode < 400) return 'info';
        if (statusCode >= 400 && statusCode < 500) return 'warning';
        if (statusCode >= 500) return 'danger';
        
        return 'secondary';
    },
    
    // Validate URL
    isValidUrl: function(string) {
        try {
            new URL(string);
            return true;
        } catch (_) {
            return false;
        }
    },
    
    // Validate JSON
    isValidJson: function(string) {
        try {
            JSON.parse(string);
            return true;
        } catch (_) {
            return false;
        }
    },
    
    // Pretty print JSON
    prettyJson: function(obj) {
        return JSON.stringify(obj, null, 2);
    },
    
    // Debounce function
    debounce: function(func, wait, immediate) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                timeout = null;
                if (!immediate) func(...args);
            };
            const callNow = immediate && !timeout;
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
            if (callNow) func(...args);
        };
    },
    
    // Throttle function
    throttle: function(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    },
    
    // Local storage helpers
    storage: {
        set: function(key, value) {
            try {
                localStorage.setItem(key, JSON.stringify(value));
                return true;
            } catch (e) {
                console.warn('Failed to save to localStorage:', e);
                return false;
            }
        },
        
        get: function(key, defaultValue = null) {
            try {
                const item = localStorage.getItem(key);
                return item ? JSON.parse(item) : defaultValue;
            } catch (e) {
                console.warn('Failed to read from localStorage:', e);
                return defaultValue;
            }
        },
        
        remove: function(key) {
            try {
                localStorage.removeItem(key);
                return true;
            } catch (e) {
                console.warn('Failed to remove from localStorage:', e);
                return false;
            }
        }
    },
    
    // Request helpers
    api: {
        get: function(endpoint, params = {}) {
            return $.get(`${HttpPlayground.apiBaseUrl}${endpoint}`, params);
        },
        
        post: function(endpoint, data = {}) {
            return $.post(`${HttpPlayground.apiBaseUrl}${endpoint}`, data);
        },
        
        put: function(endpoint, data = {}) {
            return $.ajax({
                url: `${HttpPlayground.apiBaseUrl}${endpoint}`,
                method: 'PUT',
                data: data
            });
        },
        
        delete: function(endpoint) {
            return $.ajax({
                url: `${HttpPlayground.apiBaseUrl}${endpoint}`,
                method: 'DELETE'
            });
        }
    }
};

// Initialize when document is ready
$(document).ready(function() {
    HttpPlayground.init();
    
    // Auto-hide alerts after 5 seconds
    $('.alert').each(function() {
        const alert = $(this);
        if (!alert.hasClass('alert-persistent')) {
            setTimeout(() => {
                alert.alert('close');
            }, 5000);
        }
    });
    
    // Initialize tooltips
    $('[data-bs-toggle="tooltip"]').tooltip();
    
    // Initialize popovers
    $('[data-bs-toggle="popover"]').popover();
    
    // Auto-resize textareas
    $('textarea[data-auto-resize]').each(function() {
        const textarea = this;
        textarea.style.height = 'auto';
        textarea.style.height = textarea.scrollHeight + 'px';
        
        textarea.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = this.scrollHeight + 'px';
        });
    });
});

// Export to global scope
window.HP = HttpPlayground;