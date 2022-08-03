from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.contrib.auth.models import User
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from playground.models import Collection, Request, Execution, Category, CollectionCategory
from .serializers import (
    CollectionSerializer, CollectionListSerializer,
    RequestSerializer, RequestListSerializer,
    ExecutionSerializer, ExecutionCreateSerializer,
    CategorySerializer, UserSerializer,
    RequestExecuteSerializer, CollectionCategorySerializer,
    CollectionExportSerializer
)
from .services import RequestExecutionService
import logging

logger = logging.getLogger(__name__)


class StandardResultsSetPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class CollectionViewSet(viewsets.ModelViewSet):
    serializer_class = CollectionSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_public', 'owner']
    search_fields = ['name', 'description', 'tags']
    ordering_fields = ['created_at', 'updated_at', 'name']
    ordering = ['-created_at']

    def get_queryset(self):
        user = self.request.user
        if self.action == 'list':
            return Collection.objects.filter(owner=user).prefetch_related('requests')
        return Collection.objects.filter(owner=user)

    def get_serializer_class(self):
        if self.action == 'list':
            return CollectionListSerializer
        return CollectionSerializer

    @action(detail=True, methods=['get'])
    def requests(self, request, pk=None):
        collection = self.get_object()
        requests = collection.requests.all()
        
        search = request.query_params.get('search')
        if search:
            requests = requests.filter(name__icontains=search)
        
        serializer = RequestListSerializer(requests, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def duplicate(self, request, pk=None):
        collection = self.get_object()
        new_collection = Collection.objects.create(
            name=f"{collection.name} (Copy)",
            description=collection.description,
            owner=request.user,
            tags=collection.tags
        )
        
        for req in collection.requests.all():
            Request.objects.create(
                collection=new_collection,
                name=req.name,
                description=req.description,
                method=req.method,
                url=req.url,
                headers=req.headers,
                query_params=req.query_params,
                body=req.body,
                order=req.order,
                notes=req.notes,
                tags=req.tags
            )
        
        serializer = self.get_serializer(new_collection)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        collection = self.get_object()
        from django.db.models import Count, Avg
        
        stats = {
            'total_requests': collection.requests.count(),
            'requests_by_method': collection.requests.values('method').annotate(count=Count('method')),
            'total_executions': Execution.objects.filter(request__collection=collection).count(),
            'successful_executions': Execution.objects.filter(
                request__collection=collection, 
                status='success'
            ).count(),
            'failed_executions': Execution.objects.filter(
                request__collection=collection, 
                status='error'
            ).count(),
            'avg_response_time': Execution.objects.filter(
                request__collection=collection,
                status='success',
                response_time__isnull=False
            ).aggregate(avg_time=Avg('response_time'))['avg_time'] or 0,
            'recent_executions': Execution.objects.filter(
                request__collection=collection
            ).order_by('-executed_at')[:10].values(
                'id', 'status', 'status_code', 'response_time', 'executed_at'
            )
        }
        
        return Response(stats)

    @action(detail=True, methods=['post'])
    def export(self, request, pk=None):
        collection = self.get_object()
        serializer = CollectionExportSerializer(data=request.data)
        
        if serializer.is_valid():
            format_type = serializer.validated_data.get('format', 'json')
            include_history = serializer.validated_data.get('include_history', False)
            
            export_data = {
                'collection': {
                    'name': collection.name,
                    'description': collection.description,
                    'tags': collection.tags,
                    'created_at': collection.created_at.isoformat(),
                },
                'requests': []
            }
            
            for req in collection.requests.all():
                request_data = {
                    'name': req.name,
                    'description': req.description,
                    'method': req.method,
                    'url': req.url,
                    'headers': req.headers,
                    'query_params': req.query_params,
                    'body': req.body,
                    'notes': req.notes,
                    'tags': req.tags,
                    'order': req.order,
                }
                
                if include_history:
                    request_data['executions'] = list(req.executions.all()[:10].values(
                        'status', 'status_code', 'response_time', 'executed_at'
                    ))
                
                export_data['requests'].append(request_data)
            
            if format_type == 'yaml':
                import yaml
                content = yaml.dump(export_data, default_flow_style=False)
                content_type = 'application/x-yaml'
            else:
                import json
                content = json.dumps(export_data, indent=2, default=str)
                content_type = 'application/json'
            
            response = Response(content, content_type=content_type)
            response['Content-Disposition'] = f'attachment; filename="{collection.name}.{format_type}"'
            return response
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RequestViewSet(viewsets.ModelViewSet):
    serializer_class = RequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['method', 'collection']
    search_fields = ['name', 'url', 'description', 'tags']
    ordering_fields = ['created_at', 'updated_at', 'name', 'order']
    ordering = ['order', 'created_at']

    def get_queryset(self):
        return Request.objects.filter(collection__owner=self.request.user).select_related('collection')

    def get_serializer_class(self):
        if self.action == 'list':
            return RequestListSerializer
        return RequestSerializer

    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        request_obj = self.get_object()
        serializer = RequestExecuteSerializer(data=request.data)
        
        if serializer.is_valid():
            async_execution = request.data.get('async', False)
            
            if async_execution:
                from .tasks import execute_request_async
                task = execute_request_async.delay(
                    request_obj.id,
                    request.user.id,
                    serializer.validated_data.get('headers', {}),
                    serializer.validated_data.get('query_params', {}),
                    serializer.validated_data.get('body', ''),
                    serializer.validated_data.get('timeout', 30)
                )
                return Response({
                    'task_id': task.id,
                    'status': 'pending',
                    'message': 'Request execution started asynchronously'
                }, status=status.HTTP_202_ACCEPTED)
            else:
                service = RequestExecutionService()
                execution = service.execute_request(
                    request_obj=request_obj,
                    user=request.user,
                    override_headers=serializer.validated_data.get('headers', {}),
                    override_params=serializer.validated_data.get('query_params', {}),
                    override_body=serializer.validated_data.get('body', ''),
                    timeout=serializer.validated_data.get('timeout', 30)
                )
                
                exec_serializer = ExecutionSerializer(execution)
                return Response(exec_serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        request_obj = self.get_object()
        executions = request_obj.executions.all()[:50]
        serializer = ExecutionSerializer(executions, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def duplicate(self, request, pk=None):
        original_request = self.get_object()
        new_request = Request.objects.create(
            collection=original_request.collection,
            name=f"{original_request.name} (Copy)",
            description=original_request.description,
            method=original_request.method,
            url=original_request.url,
            headers=original_request.headers,
            query_params=original_request.query_params,
            body=original_request.body,
            notes=original_request.notes,
            tags=original_request.tags
        )
        
        serializer = self.get_serializer(new_request)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ExecutionViewSet(viewsets.ModelViewSet):
    serializer_class = ExecutionSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'status_code', 'request']
    search_fields = ['request__name', 'error_message']
    ordering_fields = ['executed_at', 'response_time', 'status_code']
    ordering = ['-executed_at']
    http_method_names = ['get', 'post', 'delete']

    def get_queryset(self):
        return Execution.objects.filter(
            request__collection__owner=self.request.user
        ).select_related('request', 'user')

    def get_serializer_class(self):
        if self.action == 'create':
            return ExecutionCreateSerializer
        return ExecutionSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            request_obj = serializer.validated_data['request']
            service = RequestExecutionService()
            execution = service.execute_request(request_obj, request.user)
            
            exec_serializer = ExecutionSerializer(execution)
            return Response(exec_serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [SearchFilter]
    search_fields = ['username', 'email', 'first_name', 'last_name']

    @action(detail=False, methods=['get'])
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
