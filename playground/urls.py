from django.urls import path
from . import views

app_name = 'playground'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('collections/', views.collections_view, name='collections'),
    path('collections/<int:collection_id>/', views.collection_detail_view, name='collection_detail'),
    path('history/', views.history_view, name='history'),
    path('executions/<int:execution_id>/', views.execution_detail_view, name='execution_detail'),
]