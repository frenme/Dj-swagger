from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from playground.models import Execution


class Command(BaseCommand):
    help = 'Clean up old execution records'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Number of days to keep execution records (default: 30)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting'
        )

    def handle(self, *args, **options):
        days = options['days']
        dry_run = options['dry_run']
        
        cutoff_date = timezone.now() - timedelta(days=days)
        
        old_executions = Execution.objects.filter(executed_at__lt=cutoff_date)
        count = old_executions.count()
        
        if dry_run:
            self.stdout.write(
                self.style.WARNING(f'Would delete {count} execution records older than {days} days')
            )
        else:
            old_executions.delete()
            self.stdout.write(
                self.style.SUCCESS(f'Successfully deleted {count} execution records older than {days} days')
            )