"""
Custom decorators for resume_generator project.
"""
import functools
import logging
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.contrib import messages
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_http_methods

logger = logging.getLogger(__name__)


def ajax_login_required(view_func):
    """
    Decorator that ensures user is logged in for AJAX requests.
    Returns JSON response for AJAX requests instead of redirect.
    """
    @functools.wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
               request.content_type == 'application/json':
                return JsonResponse({
                    'success': False,
                    'error': {
                        'code': 'AUTHENTICATION_REQUIRED',
                        'message': 'Authentication required'
                    }
                }, status=401)
            else:
                return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def rate_limit(max_requests=100, window=3600):
    """
    Simple rate limiting decorator.
    
    Args:
        max_requests: Maximum number of requests allowed
        window: Time window in seconds
    """
    def decorator(view_func):
        @functools.wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            # This is a simplified implementation
            # In production, you'd use Redis or another caching mechanism
            from django.core.cache import cache
            from django.utils import timezone
            import time
            
            # Get client IP
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                ip = x_forwarded_for.split(',')[0].strip()
            else:
                ip = request.META.get('REMOTE_ADDR')
            
            # Create cache key
            cache_key = f"rate_limit_{ip}_{view_func.__name__}"
            
            # Get current request count
            request_data = cache.get(cache_key, {'count': 0, 'window_start': time.time()})
            
            # Reset window if expired
            if time.time() - request_data['window_start'] > window:
                request_data = {'count': 0, 'window_start': time.time()}
            
            # Check if rate limit exceeded
            if request_data['count'] >= max_requests:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                   request.content_type == 'application/json':
                    return JsonResponse({
                        'success': False,
                        'error': {
                            'code': 'RATE_LIMIT_EXCEEDED',
                            'message': f'Rate limit exceeded. Try again later.'
                        }
                    }, status=429)
                else:
                    messages.error(request, 'Rate limit exceeded. Try again later.')
                    return redirect('home')
            
            # Increment count
            request_data['count'] += 1
            cache.set(cache_key, request_data, window)
            
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator


def require_ajax(view_func):
    """
    Decorator that ensures the request is an AJAX request.
    """
    @functools.wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if request.headers.get('X-Requested-With') != 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'error': {
                    'code': 'AJAX_REQUIRED',
                    'message': 'This endpoint requires an AJAX request'
                }
            }, status=400)
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def log_api_calls(view_func):
    """
    Decorator to log API calls for debugging and monitoring.
    """
    @functools.wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        # Log request details
        logger.info(f"API Call: {request.method} {request.path} by {request.user}")
        
        # Execute view
        response = view_func(request, *args, **kwargs)
        
        # Log response details
        if hasattr(response, 'status_code'):
            logger.info(f"API Response: {response.status_code}")
        
        return response
    return _wrapped_view


def validate_json_payload(view_func):
    """
    Decorator that validates JSON payload for POST/PUT requests.
    """
    @functools.wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if request.method in ['POST', 'PUT', 'PATCH']:
            if request.content_type != 'application/json':
                return JsonResponse({
                    'success': False,
                    'error': {
                        'code': 'INVALID_CONTENT_TYPE',
                        'message': 'Content-Type must be application/json'
                    }
                }, status=400)
            
            try:
                # Try to parse JSON
                request.json_data = request.body.decode('utf-8')
                if not request.json_data:
                    request.json_data = '{}'
            except Exception as e:
                return JsonResponse({
                    'success': False,
                    'error': {
                        'code': 'INVALID_JSON',
                        'message': 'Invalid JSON payload'
                    }
                }, status=400)
        
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def catch_exceptions(view_func):
    """
    Decorator that catches exceptions and returns appropriate JSON responses.
    """
    @functools.wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        try:
            return view_func(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"Exception in {view_func.__name__}: {str(e)}")
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
               request.content_type == 'application/json':
                return JsonResponse({
                    'success': False,
                    'error': {
                        'code': 'INTERNAL_ERROR',
                        'message': 'An internal error occurred'
                    }
                }, status=500)
            else:
                messages.error(request, 'An error occurred. Please try again.')
                return redirect('home')
    return _wrapped_view


def subscription_required(view_func):
    """
    Decorator that ensures user has an active subscription.
    """
    @functools.wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
               request.content_type == 'application/json':
                return JsonResponse({
                    'success': False,
                    'error': {
                        'code': 'AUTHENTICATION_REQUIRED',
                        'message': 'Authentication required'
                    }
                }, status=401)
            else:
                return redirect('login')
        
        # Check if user has premium subscription
        # This is a placeholder - implement based on your subscription model
        # has_subscription = hasattr(request.user, 'subscription') and request.user.subscription.is_active
        has_subscription = True  # Placeholder
        
        if not has_subscription:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
               request.content_type == 'application/json':
                return JsonResponse({
                    'success': False,
                    'error': {
                        'code': 'SUBSCRIPTION_REQUIRED',
                        'message': 'Premium subscription required'
                    }
                }, status=403)
            else:
                messages.error(request, 'Premium subscription required for this feature.')
                return redirect('pricing')
        
        return view_func(request, *args, **kwargs)
    return _wrapped_view


# Method decorator versions for class-based views
ajax_login_required_m = method_decorator(ajax_login_required)
rate_limit_m = method_decorator(rate_limit)
require_ajax_m = method_decorator(require_ajax)
log_api_calls_m = method_decorator(log_api_calls)
validate_json_payload_m = method_decorator(validate_json_payload)
catch_exceptions_m = method_decorator(catch_exceptions)
subscription_required_m = method_decorator(subscription_required)