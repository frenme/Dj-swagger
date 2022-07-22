from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import views as auth_views
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from .models import Collection, Request, Execution


@login_required
def collections_view(request):
    return render(request, 'playground/collections.html')


@login_required
def collection_detail_view(request, collection_id):
    collection = get_object_or_404(Collection, id=collection_id, owner=request.user)
    return render(request, 'playground/collection_detail.html', {'collection': collection})


@login_required
def history_view(request):
    executions = Execution.objects.filter(
        request__collection__owner=request.user
    ).select_related('request', 'user').order_by('-executed_at')
    
    paginator = Paginator(executions, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'playground/history.html', {
        'executions': page_obj,
        'total_executions': executions.count()
    })


@login_required
def execution_detail_view(request, execution_id):
    execution = get_object_or_404(
        Execution, 
        id=execution_id, 
        request__collection__owner=request.user
    )
    return render(request, 'playground/execution_detail.html', {'execution': execution})


def home_view(request):
    if request.user.is_authenticated:
        return redirect('playground:collections')
    return render(request, 'playground/home.html')


class CustomLoginView(auth_views.LoginView):
    template_name = 'registration/login.html'
    
    def get_success_url(self):
        return '/playground/collections/'


class CustomLogoutView(auth_views.LogoutView):
    next_page = '/'
