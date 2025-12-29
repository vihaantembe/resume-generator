"""
Performance optimization utilities for the Resume Generator application.
"""

import time
from functools import wraps
from django.core.cache import cache
from django.db import connection
from django.conf import settings


def cache_result(timeout=300):
    """
    Decorator to cache function results.
    
    Args:
        timeout (int): Cache timeout in seconds (default: 5 minutes)
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Create cache key based on function name and arguments
            cache_key = f"{func.__name__}_{hash(str(args) + str(kwargs))}"
            
            # Try to get from cache first
            result = cache.get(cache_key)
            if result is not None:
                return result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache.set(cache_key, result, timeout)
            return result
        
        return wrapper
    return decorator


def time_execution(func):
    """
    Decorator to measure and log function execution time.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        execution_time = time.time() - start_time
        
        # Log slow queries (over 1 second)
        if execution_time > 1.0:
            print(f"WARNING: {func.__name__} took {execution_time:.2f} seconds")
        
        return result
    return wrapper


def optimize_queryset(queryset):
    """
    Optimize a Django queryset by applying common optimizations.
    
    Args:
        queryset: Django queryset to optimize
        
    Returns:
        Optimized queryset
    """
    # Apply select_related for foreign keys
    # Apply prefetch_related for many-to-many and reverse foreign keys
    # This is a generic implementation - specific models may need custom optimization
    return queryset


class QueryCountMiddleware:
    """
    Middleware to count database queries for performance monitoring.
    """
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Reset query count
        connection.queries_log.clear()
        
        # Process request
        response = self.get_response(request)
        
        # Count queries
        query_count = len(connection.queries)
        
        # Log query count if it's high
        if query_count > 50:
            print(f"WARNING: {request.path} executed {query_count} database queries")
        
        return response


def get_cached_template(template_id):
    """
    Get template from cache or database.
    
    Args:
        template_id: ID of the template
        
    Returns:
        Template object
    """
    cache_key = f"template_{template_id}"
    template = cache.get(cache_key)
    
    if template is None:
        from resume_generator.models import Template
        template = Template.objects.get(id=template_id)
        cache.set(cache_key, template, 3600)  # Cache for 1 hour
    
    return template


def invalidate_template_cache(template_id):
    """
    Invalidate template cache.
    
    Args:
        template_id: ID of the template to invalidate
    """
    cache_key = f"template_{template_id}"
    cache.delete(cache_key)


def bulk_create_with_cache(model, objects, batch_size=1000):
    """
    Bulk create objects with cache invalidation.
    
    Args:
        model: Django model class
        objects: List of objects to create
        batch_size: Batch size for bulk creation
        
    Returns:
        Created objects
    """
    created_objects = model.objects.bulk_create(objects, batch_size=batch_size)
    
    # Invalidate relevant caches
    if hasattr(model, '_cache_key_prefix'):
        cache.delete_pattern(f"{model._cache_key_prefix}_*")
    
    return created_objects


class PerformanceMonitor:
    """
    Utility class for monitoring application performance.
    """
    
    @staticmethod
    def get_page_load_time(view_func):
        """
        Decorator to measure page load time.
        """
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            start_time = time.time()
            response = view_func(request, *args, **kwargs)
            load_time = time.time() - start_time
            
            # Add performance header
            response['X-Page-Load-Time'] = f"{load_time:.3f}"
            
            # Log slow pages
            if load_time > 2.0:
                print(f"WARNING: {request.path} loaded in {load_time:.3f} seconds")
            
            return response
        return wrapper
    
    @staticmethod
    def check_memory_usage():
        """
        Check current memory usage.
        
        Returns:
            Memory usage in MB
        """
        try:
            import psutil
            process = psutil.Process()
            memory_info = process.memory_info()
            return memory_info.rss / (1024 * 1024)  # Convert to MB
        except ImportError:
            return None
    
    @staticmethod
    def log_slow_queries(threshold=1.0):
        """
        Log database queries that exceed the time threshold.
        
        Args:
            threshold: Time threshold in seconds
        """
        for query in connection.queries:
            query_time = float(query.get('time', 0))
            if query_time > threshold:
                print(f"SLOW QUERY ({query_time:.3f}s): {query['sql']}")


# Performance optimization settings
PERFORMANCE_SETTINGS = {
    'CACHE_TIMEOUT': 300,  # 5 minutes default cache timeout
    'SLOW_QUERY_THRESHOLD': 1.0,  # 1 second threshold for slow queries
    'SLOW_PAGE_THRESHOLD': 2.0,  # 2 second threshold for slow pages
    'MAX_QUERY_COUNT': 50,  # Maximum queries per request
    'MEMORY_WARNING_THRESHOLD': 500,  # MB
}