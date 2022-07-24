import pytest
from django.contrib.auth.models import User
from playground.models import Collection, Request, Execution, Category


@pytest.mark.django_db
class TestModels:
    
    def test_create_user(self):
        user = User.objects.create_user(username='testuser', password='testpass')
        assert user.username == 'testuser'
        assert user.check_password('testpass')
    
    def test_create_collection(self):
        user = User.objects.create_user(username='testuser', password='testpass')
        collection = Collection.objects.create(
            name='Test Collection',
            description='Test Description',
            owner=user,
            tags='test, api'
        )
        
        assert collection.name == 'Test Collection'
        assert collection.owner == user
        assert collection.tags_list == ['test', 'api']
    
    def test_create_request(self):
        user = User.objects.create_user(username='testuser', password='testpass')
        collection = Collection.objects.create(
            name='Test Collection',
            owner=user
        )
        request = Request.objects.create(
            collection=collection,
            name='Test Request',
            method='GET',
            url='https://api.example.com/test',
            headers={'Content-Type': 'application/json'},
            query_params={'param1': 'value1'},
            body='{"test": "data"}',
            tags='test, endpoint'
        )
        
        assert request.name == 'Test Request'
        assert request.method == 'GET'
        assert request.collection == collection
        assert request.tags_list == ['test', 'endpoint']
    
    def test_create_execution(self):
        user = User.objects.create_user(username='testuser', password='testpass')
        collection = Collection.objects.create(name='Test Collection', owner=user)
        request = Request.objects.create(
            collection=collection,
            name='Test Request',
            method='GET',
            url='https://api.example.com/test'
        )
        execution = Execution.objects.create(
            request=request,
            user=user,
            status='success',
            status_code=200,
            response_time=0.5,
            response_body='{"result": "success"}'
        )
        
        assert execution.request == request
        assert execution.user == user
        assert execution.status == 'success'
        assert execution.is_successful
    
    def test_create_category(self):
        category = Category.objects.create(
            name='API Testing',
            color='#007bff',
            description='Category for API testing requests'
        )
        
        assert category.name == 'API Testing'
        assert category.color == '#007bff'