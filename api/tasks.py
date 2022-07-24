from celery import shared_task
from django.contrib.auth.models import User
from playground.models import Request, Execution
from .services import RequestExecutionService
import logging

logger = logging.getLogger(__name__)


@shared_task
def execute_request_async(request_id, user_id, override_headers=None, override_params=None, override_body=None, timeout=30):
    try:
        request_obj = Request.objects.get(id=request_id)
        user = User.objects.get(id=user_id)
        
        service = RequestExecutionService()
        execution = service.execute_request(
            request_obj=request_obj,
            user=user,
            override_headers=override_headers or {},
            override_params=override_params or {},
            override_body=override_body or '',
            timeout=timeout
        )
        
        logger.info(f"Async execution completed for request {request_id}, execution {execution.id}")
        return execution.id
        
    except Request.DoesNotExist:
        logger.error(f"Request {request_id} not found")
        raise
    except User.DoesNotExist:
        logger.error(f"User {user_id} not found")
        raise
    except Exception as e:
        logger.error(f"Error in async execution: {str(e)}")
        raise


@shared_task
def cleanup_old_executions():
    from datetime import datetime, timedelta
    
    cutoff_date = datetime.now() - timedelta(days=30)
    old_executions = Execution.objects.filter(executed_at__lt=cutoff_date)
    count = old_executions.count()
    old_executions.delete()
    
    logger.info(f"Cleaned up {count} old executions")
    return count


@shared_task
def generate_collection_stats(collection_id):
    from playground.models import Collection
    from django.db.models import Count, Avg
    
    try:
        collection = Collection.objects.get(id=collection_id)
        
        stats = {
            'total_requests': collection.requests.count(),
            'total_executions': Execution.objects.filter(request__collection=collection).count(),
            'successful_executions': Execution.objects.filter(
                request__collection=collection, 
                status='success'
            ).count(),
            'avg_response_time': Execution.objects.filter(
                request__collection=collection,
                status='success',
                response_time__isnull=False
            ).aggregate(avg_time=Avg('response_time'))['avg_time'] or 0
        }
        
        logger.info(f"Generated stats for collection {collection_id}: {stats}")
        return stats
        
    except Collection.DoesNotExist:
        logger.error(f"Collection {collection_id} not found")
        raise