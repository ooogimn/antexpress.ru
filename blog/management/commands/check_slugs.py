from django.core.management.base import BaseCommand
from blog.models import Post

class Command(BaseCommand):
    help = 'Проверяет все slug\'и в базе данных'

    def handle(self, *args, **options):
        self.stdout.write('Проверка slug\'ов в базе данных...')
        
        # Проверяем все посты
        posts = Post.objects.all()
        self.stdout.write(f'Всего постов: {posts.count()}')
        
        empty_slugs = 0
        none_slugs = 0
        valid_slugs = 0
        
        for post in posts:
            if post.slug is None:
                none_slugs += 1
                self.stdout.write(f'  Пост "{post.title}" (ID: {post.id}) - slug: None')
            elif post.slug == '':
                empty_slugs += 1
                self.stdout.write(f'  Пост "{post.title}" (ID: {post.id}) - slug: "" (пустой)')
            else:
                valid_slugs += 1
                self.stdout.write(f'  Пост "{post.title}" (ID: {post.id}) - slug: "{post.slug}"')
        
        self.stdout.write('\n=== РЕЗУЛЬТАТЫ ===')
        self.stdout.write(f'Валидных slug\'ов: {valid_slugs}')
        self.stdout.write(f'Пустых slug\'ов: {empty_slugs}')
        self.stdout.write(f'None slug\'ов: {none_slugs}')
        
        if empty_slugs == 0 and none_slugs == 0:
            self.stdout.write(self.style.SUCCESS('Все slug\'и корректны!'))
        else:
            self.stdout.write(self.style.WARNING(f'Найдено проблемных slug\'ов: {empty_slugs + none_slugs}'))
            if empty_slugs > 0:
                self.stdout.write(f'Запустите команду: python manage.py fix_empty_slugs')


