from django.core.management.base import BaseCommand
from django.utils.text import slugify
from blog.models import Post
import re

class Command(BaseCommand):
    help = 'Исправляет посты с пустыми slug\'ами'

    def handle(self, *args, **options):
        self.stdout.write('Поиск постов с пустыми slug\'ами...')
        
        # Находим посты с пустыми slug'ами
        posts_with_empty_slugs = Post.objects.filter(slug='')
        self.stdout.write(f'Найдено постов с пустыми slug\'ами: {posts_with_empty_slugs.count()}')
        
        if posts_with_empty_slugs.count() == 0:
            self.stdout.write(self.style.SUCCESS('Все посты имеют корректные slug\'и!'))
            return
        
        fixed_count = 0
        for post in posts_with_empty_slugs:
            try:
                # Генерируем slug из заголовка
                base_slug = slugify(post.title)
                if not base_slug:
                    # Если slugify вернул пустую строку, создаем простой slug
                    simple_title = post.title.lower()
                    # Заменяем кириллические символы на латинские аналоги
                    simple_title = simple_title.replace('а', 'a').replace('б', 'b').replace('в', 'v').replace('г', 'g')
                    simple_title = simple_title.replace('д', 'd').replace('е', 'e').replace('ё', 'e').replace('ж', 'zh')
                    simple_title = simple_title.replace('з', 'z').replace('и', 'i').replace('й', 'y').replace('к', 'k')
                    simple_title = simple_title.replace('л', 'l').replace('м', 'm').replace('н', 'n').replace('о', 'o')
                    simple_title = simple_title.replace('п', 'p').replace('р', 'r').replace('с', 's').replace('т', 't')
                    simple_title = simple_title.replace('у', 'u').replace('ф', 'f').replace('х', 'h').replace('ц', 'ts')
                    simple_title = simple_title.replace('ч', 'ch').replace('ш', 'sh').replace('щ', 'sch').replace('ъ', '')
                    simple_title = simple_title.replace('ы', 'y').replace('ь', '').replace('э', 'e').replace('ю', 'yu')
                    simple_title = simple_title.replace('я', 'ya')
                    
                    # Убираем все не-ASCII символы и заменяем пробелы на дефисы
                    base_slug = re.sub(r'[^a-z0-9\s-]', '', simple_title).strip()
                    base_slug = re.sub(r'\s+', '-', base_slug)
                    
                    if not base_slug:
                        base_slug = f"post-{post.id}"
                
                # Проверяем уникальность slug
                slug = base_slug
                counter = 1
                while Post.objects.filter(slug=slug).exclude(id=post.id).exists():
                    slug = f"{base_slug}-{counter}"
                    counter += 1
                
                # Обновляем slug
                old_slug = post.slug
                post.slug = slug
                post.save()
                
                self.stdout.write(f'Исправлен slug для поста "{post.title}": "{old_slug}" -> "{slug}"')
                fixed_count += 1
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Ошибка при исправлении slug для поста "{post.title}": {e}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'Успешно исправлено {fixed_count} slug\'ов!')
        )


