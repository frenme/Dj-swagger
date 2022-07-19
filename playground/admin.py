from django.contrib import admin
from .models import Collection, Request, Execution, Category, CollectionCategory


@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'is_public', 'created_at', 'requests_count')
    list_filter = ('is_public', 'created_at', 'owner')
    search_fields = ('name', 'description', 'tags')
    readonly_fields = ('created_at', 'updated_at')

    def requests_count(self, obj):
        return obj.requests.count()
    requests_count.short_description = 'Requests'


@admin.register(Request)
class RequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'method', 'collection', 'url_preview', 'created_at')
    list_filter = ('method', 'collection', 'created_at')
    search_fields = ('name', 'url', 'description', 'tags')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('collection', 'order', 'created_at')

    def url_preview(self, obj):
        return obj.url[:50] + '...' if len(obj.url) > 50 else obj.url
    url_preview.short_description = 'URL'


@admin.register(Execution)
class ExecutionAdmin(admin.ModelAdmin):
    list_display = ('request', 'user', 'status', 'status_code', 'response_time', 'executed_at')
    list_filter = ('status', 'status_code', 'executed_at', 'user')
    search_fields = ('request__name', 'user__username', 'error_message')
    readonly_fields = ('executed_at',)
    date_hierarchy = 'executed_at'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('request', 'user')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'color', 'description', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at',)


@admin.register(CollectionCategory)
class CollectionCategoryAdmin(admin.ModelAdmin):
    list_display = ('collection', 'category', 'created_at')
    list_filter = ('category', 'created_at')
    readonly_fields = ('created_at',)
