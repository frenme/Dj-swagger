from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CollectionViewSet, RequestViewSet, ExecutionViewSet,
    CategoryViewSet, UserViewSet
)

router = DefaultRouter()
router.register(r'collections', CollectionViewSet, basename='collection')
router.register(r'requests', RequestViewSet, basename='request')
router.register(r'executions', ExecutionViewSet, basename='execution')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
]