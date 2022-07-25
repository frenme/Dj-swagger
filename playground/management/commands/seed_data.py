from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from playground.models import Collection, Request, Category
import random


class Command(BaseCommand):
    help = 'Seed the database with sample data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--users',
            type=int,
            default=3,
            help='Number of users to create'
        )
        parser.add_argument(
            '--collections',
            type=int,
            default=5,
            help='Number of collections per user'
        )
        parser.add_argument(
            '--requests',
            type=int,
            default=10,
            help='Number of requests per collection'
        )

    def handle(self, *args, **options):
        users_count = options['users']
        collections_count = options['collections']
        requests_count = options['requests']
        
        self.stdout.write('Creating categories...')
        categories = [
            Category.objects.get_or_create(name='API Testing', color='#007bff')[0],
            Category.objects.get_or_create(name='Authentication', color='#28a745')[0],
            Category.objects.get_or_create(name='Data Management', color='#ffc107')[0],
            Category.objects.get_or_create(name='User Management', color='#dc3545')[0],
            Category.objects.get_or_create(name='File Operations', color='#6f42c1')[0],
        ]
        
        self.stdout.write('Creating users...')
        for i in range(users_count):
            username = f'user{i+1}'
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@example.com',
                    'first_name': f'User {i+1}',
                    'last_name': 'Test'
                }
            )
            if created:
                user.set_password('testpass123')
                user.save()
            
            self.stdout.write(f'Creating collections for {username}...')
            for j in range(collections_count):
                collection_name = f'{username} Collection {j+1}'
                collection, created = Collection.objects.get_or_create(
                    name=collection_name,
                    owner=user,
                    defaults={
                        'description': f'Sample collection for testing {j+1}',
                        'tags': f'test, api, collection{j+1}',
                        'is_public': random.choice([True, False])
                    }
                )
                
                if created:
                    self.stdout.write(f'Creating requests for {collection_name}...')
                    sample_endpoints = [
                        ('GET', 'https://jsonplaceholder.typicode.com/posts', 'Get all posts'),
                        ('GET', 'https://jsonplaceholder.typicode.com/posts/1', 'Get single post'),
                        ('POST', 'https://jsonplaceholder.typicode.com/posts', 'Create post'),
                        ('PUT', 'https://jsonplaceholder.typicode.com/posts/1', 'Update post'),
                        ('DELETE', 'https://jsonplaceholder.typicode.com/posts/1', 'Delete post'),
                        ('GET', 'https://jsonplaceholder.typicode.com/users', 'Get users'),
                        ('GET', 'https://httpbin.org/get', 'Test GET request'),
                        ('POST', 'https://httpbin.org/post', 'Test POST request'),
                        ('GET', 'https://api.github.com/repos/django/django', 'GitHub API test'),
                        ('GET', 'https://httpbin.org/status/200', 'Status test'),
                    ]
                    
                    for k in range(min(requests_count, len(sample_endpoints))):
                        method, url, description = sample_endpoints[k]
                        
                        headers = {}
                        body = ''
                        query_params = {}
                        
                        if method in ['POST', 'PUT', 'PATCH']:
                            headers = {'Content-Type': 'application/json'}
                            if 'jsonplaceholder' in url:
                                body = '{"title": "Test Title", "body": "Test Body", "userId": 1}'
                            elif 'httpbin' in url:
                                body = '{"test": "data", "message": "Hello World"}'
                        
                        if 'httpbin.org/get' in url:
                            query_params = {'test': 'value', 'demo': 'true'}
                        
                        Request.objects.create(
                            collection=collection,
                            name=f'{method} {description}',
                            description=description,
                            method=method,
                            url=url,
                            headers=headers,
                            query_params=query_params,
                            body=body,
                            order=k,
                            tags=f'{method.lower()}, test, demo'
                        )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {users_count} users with '
                f'{collections_count} collections each and '
                f'{requests_count} requests per collection'
            )
        )