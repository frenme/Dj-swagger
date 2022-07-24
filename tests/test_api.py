import pytest
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth.models import User
from playground.models import Collection, Request, Execution


@pytest.mark.django_db
class TestAPI:
    
    def setup_method(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.client.force_authenticate(user=self.user)
    
    def test_create_collection(self):
        data = {
            'name': 'Test Collection',
            'description': 'Test Description',
            'tags': 'test, api',
            'is_public': False
        }
        
        response = self.client.post('/api/v1/collections/', data)
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['name'] == 'Test Collection'
        assert response.data['owner']['username'] == 'testuser'
    
    def test_list_collections(self):
        collection = Collection.objects.create(
            name='Test Collection',
            owner=self.user
        )
        
        response = self.client.get('/api/v1/collections/')
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['name'] == 'Test Collection'
    
    def test_create_request(self):
        collection = Collection.objects.create(
            name='Test Collection',
            owner=self.user
        )
        
        data = {
            'collection': collection.id,
            'name': 'Test Request',
            'method': 'GET',
            'url': 'https://api.example.com/test',
            'headers': {'Content-Type': 'application/json'},
            'query_params': {'param1': 'value1'}
        }
        
        response = self.client.post('/api/v1/requests/', data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['name'] == 'Test Request'
        assert response.data['collection'] == collection.id
    
    def test_list_requests(self):
        collection = Collection.objects.create(
            name='Test Collection',
            owner=self.user
        )
        request = Request.objects.create(
            collection=collection,
            name='Test Request',
            method='GET',
            url='https://api.example.com/test'
        )
        
        response = self.client.get('/api/v1/requests/')
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['name'] == 'Test Request'
    
    def test_unauthorized_access(self):
        client = APIClient()
        response = client.get('/api/v1/collections/')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_collection_ownership(self):
        other_user = User.objects.create_user(username='otheruser', password='testpass')
        collection = Collection.objects.create(
            name='Other Collection',
            owner=other_user
        )
        
        response = self.client.get('/api/v1/collections/')
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 0