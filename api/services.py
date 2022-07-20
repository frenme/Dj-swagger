import httpx
import time
import json
import logging
from typing import Dict, Any, Optional
from playground.models import Request, Execution
from django.contrib.auth.models import User

logger = logging.getLogger(__name__)


class RequestExecutionService:
    def __init__(self):
        self.default_timeout = 30
        self.max_timeout = 300

    def execute_request(
        self,
        request_obj: Request,
        user: User,
        override_headers: Optional[Dict[str, str]] = None,
        override_params: Optional[Dict[str, Any]] = None,
        override_body: Optional[str] = None,
        timeout: Optional[int] = None
    ) -> Execution:
        timeout = timeout or self.default_timeout
        timeout = min(timeout, self.max_timeout)

        execution = Execution.objects.create(
            request=request_obj,
            user=user,
            status='pending'
        )

        try:
            headers = self._merge_headers(request_obj.headers, override_headers or {})
            params = self._merge_params(request_obj.query_params, override_params or {})
            body = override_body if override_body is not None else request_obj.body

            execution.request_headers = headers
            execution.request_body = body
            execution.request_url = self._build_url(request_obj.url, params)

            start_time = time.time()
            
            with httpx.Client(timeout=timeout) as client:
                response = self._make_request(
                    client=client,
                    method=request_obj.method,
                    url=request_obj.url,
                    headers=headers,
                    params=params,
                    body=body
                )

            end_time = time.time()
            response_time = end_time - start_time

            execution.status = 'success'
            execution.status_code = response.status_code
            execution.response_time = response_time
            execution.response_headers = dict(response.headers)
            execution.response_body = response.text

        except httpx.TimeoutException:
            execution.status = 'timeout'
            execution.error_message = f'Request timed out after {timeout} seconds'
            logger.warning(f'Request {request_obj.id} timed out for user {user.id}')

        except httpx.RequestError as e:
            execution.status = 'error'
            execution.error_message = f'Request error: {str(e)}'
            logger.error(f'Request error for request {request_obj.id}: {str(e)}')

        except Exception as e:
            execution.status = 'error'
            execution.error_message = f'Unexpected error: {str(e)}'
            logger.error(f'Unexpected error for request {request_obj.id}: {str(e)}')

        finally:
            execution.save()

        return execution

    def _make_request(
        self,
        client: httpx.Client,
        method: str,
        url: str,
        headers: Dict[str, str],
        params: Dict[str, Any],
        body: str
    ) -> httpx.Response:
        request_kwargs = {
            'method': method.upper(),
            'url': url,
            'headers': headers,
            'params': params
        }

        if method.upper() in ['POST', 'PUT', 'PATCH'] and body:
            content_type = headers.get('Content-Type', '').lower()
            
            if 'application/json' in content_type:
                try:
                    request_kwargs['json'] = json.loads(body)
                except json.JSONDecodeError:
                    request_kwargs['content'] = body
            else:
                request_kwargs['content'] = body

        return client.request(**request_kwargs)

    def _merge_headers(self, base_headers: Dict[str, str], override_headers: Dict[str, str]) -> Dict[str, str]:
        merged = base_headers.copy()
        merged.update(override_headers)
        
        cleaned = {}
        for key, value in merged.items():
            if key and value:
                cleaned[str(key).strip()] = str(value).strip()
        
        return cleaned

    def _merge_params(self, base_params: Dict[str, Any], override_params: Dict[str, Any]) -> Dict[str, Any]:
        merged = base_params.copy()
        merged.update(override_params)
        
        cleaned = {}
        for key, value in merged.items():
            if key and value is not None:
                cleaned[str(key).strip()] = value
        
        return cleaned

    def _build_url(self, base_url: str, params: Dict[str, Any]) -> str:
        if not params:
            return base_url
        
        param_string = '&'.join([f'{key}={value}' for key, value in params.items()])
        separator = '&' if '?' in base_url else '?'
        return f'{base_url}{separator}{param_string}'