from django.core.management.base import BaseCommand
from blog.models import Category, Tag

class Command(BaseCommand):
    help = 'Проверяет существующие категории и теги'

    def handle(self, *args, **options):
        self.stdout.write('=== КАТЕГОРИИ ===')
        categories = Category.objects.all()
        if categories:
            for cat in categories:
                self.stdout.write(f'- {cat.name} (slug: {cat.slug})')
        else:
            self.stdout.write('Категории не найдены')
        
        self.stdout.write('\n=== ТЕГИ ===')
        tags = Tag.objects.all()
        if tags:
            for tag in tags:
                self.stdout.write(f'- {tag.name} (slug: {tag.slug})')
        else:
            self.stdout.write('Теги не найдены')


