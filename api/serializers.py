from rest_framework import serializers
from django.contrib.auth.models import User
from playground.models import Collection, Request, Execution, Category, CollectionCategory


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined']
        read_only_fields = ['id', 'date_joined']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class CollectionSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)
    requests_count = serializers.SerializerMethodField()
    categories = CategorySerializer(many=True, read_only=True, source='collectioncategory_set.category')
    tags_list = serializers.ReadOnlyField()

    class Meta:
        model = Collection
        fields = ['id', 'name', 'description', 'owner', 'created_at', 'updated_at', 
                 'is_public', 'tags', 'tags_list', 'requests_count', 'categories']
        read_only_fields = ['id', 'created_at', 'updated_at', 'owner']

    def get_requests_count(self, obj):
        return obj.requests.count()

    def create(self, validated_data):
        validated_data['owner'] = self.context['request'].user
        return super().create(validated_data)


class CollectionListSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)
    requests_count = serializers.SerializerMethodField()
    tags_list = serializers.ReadOnlyField()

    class Meta:
        model = Collection
        fields = ['id', 'name', 'description', 'owner', 'created_at', 'updated_at',
                 'is_public', 'tags', 'tags_list', 'requests_count']

    def get_requests_count(self, obj):
        return obj.requests.count()


class RequestSerializer(serializers.ModelSerializer):
    collection_name = serializers.CharField(source='collection.name', read_only=True)
    tags_list = serializers.ReadOnlyField()
    executions_count = serializers.SerializerMethodField()
    last_execution = serializers.SerializerMethodField()

    class Meta:
        model = Request
        fields = ['id', 'collection', 'collection_name', 'name', 'description', 'method', 'url',
                 'headers', 'query_params', 'body', 'created_at', 'updated_at', 'order',
                 'notes', 'tags', 'tags_list', 'executions_count', 'last_execution']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_executions_count(self, obj):
        return obj.executions.count()

    def get_last_execution(self, obj):
        last_exec = obj.executions.first()
        if last_exec:
            return {
                'id': last_exec.id,
                'status': last_exec.status,
                'status_code': last_exec.status_code,
                'response_time': last_exec.response_time,
                'executed_at': last_exec.executed_at
            }
        return None

    def validate_collection(self, value):
        user = self.context['request'].user
        if value.owner != user:
            raise serializers.ValidationError("You can only add requests to your own collections.")
        return value


class RequestListSerializer(serializers.ModelSerializer):
    collection_name = serializers.CharField(source='collection.name', read_only=True)
    tags_list = serializers.ReadOnlyField()

    class Meta:
        model = Request
        fields = ['id', 'collection', 'collection_name', 'name', 'method', 'url',
                 'created_at', 'updated_at', 'order', 'tags', 'tags_list']


class ExecutionSerializer(serializers.ModelSerializer):
    request_name = serializers.CharField(source='request.name', read_only=True)
    request_method = serializers.CharField(source='request.method', read_only=True)
    user = UserSerializer(read_only=True)
    is_successful = serializers.ReadOnlyField()

    class Meta:
        model = Execution
        fields = ['id', 'request', 'request_name', 'request_method', 'user', 'executed_at',
                 'status', 'status_code', 'response_time', 'response_headers', 'response_body',
                 'error_message', 'request_headers', 'request_body', 'request_url', 'is_successful']
        read_only_fields = ['id', 'executed_at', 'user']


class ExecutionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Execution
        fields = ['request']

    def validate_request(self, value):
        user = self.context['request'].user
        if value.collection.owner != user:
            raise serializers.ValidationError("You can only execute requests from your own collections.")
        return value

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class RequestExecuteSerializer(serializers.Serializer):
    headers = serializers.JSONField(required=False, default=dict)
    query_params = serializers.JSONField(required=False, default=dict)
    body = serializers.CharField(required=False, default='', allow_blank=True)
    timeout = serializers.IntegerField(required=False, default=30, min_value=1, max_value=300)
    async_execution = serializers.BooleanField(required=False, default=False)

    def validate_timeout(self, value):
        if value > 300:
            raise serializers.ValidationError("Timeout cannot exceed 300 seconds.")
        return value
    
    def validate_headers(self, value):
        from playground.utils import sanitize_headers
        return sanitize_headers(value)


class CollectionExportSerializer(serializers.Serializer):
    format = serializers.ChoiceField(choices=['json', 'yaml'], default='json')
    include_history = serializers.BooleanField(default=False)


class CollectionCategorySerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = CollectionCategory
        fields = ['id', 'collection', 'category', 'category_id', 'created_at']
        read_only_fields = ['id', 'created_at']