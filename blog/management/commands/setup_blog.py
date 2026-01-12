from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from blog.models import Category, Tag, SiteSettings

User = get_user_model()


class Command(BaseCommand):
    help = 'Настройка базовых данных для блога'

    def handle(self, *args, **options):
        self.stdout.write('Настройка блога...')
        
        # Создание категорий
        categories_data = [
            {
                'name': 'Новости компании',
                'description': 'Новости и события компании ANTEXPRESS',
                'icon': 'fas fa-newspaper',
                'color': '#007bff'
            },
            {
                'name': 'Проекты СМР',
                'description': 'Обновления и прогресс строительно-монтажных работ',
                'icon': 'fas fa-hard-hat',
                'color': '#28a745'
            },
            {
                'name': 'Технологии',
                'description': 'Новые технологии и инновации в строительстве',
                'icon': 'fas fa-cogs',
                'color': '#ffc107'
            },
            {
                'name': 'Вакансии',
                'description': 'Открытые вакансии в компании',
                'icon': 'fas fa-briefcase',
                'color': '#dc3545'
            },
            {
                'name': 'Достижения',
                'description': 'Награды, сертификаты и достижения компании',
                'icon': 'fas fa-trophy',
                'color': '#6f42c1'
            },
            {
                'name': 'Полезные статьи',
                'description': 'Полезная информация для клиентов и партнеров',
                'icon': 'fas fa-book',
                'color': '#17a2b8'
            }
        ]
        
        for cat_data in categories_data:
            try:
                # Создаем slug из названия
                slug = slugify(cat_data['name'])
                if not slug:  # Если slugify вернул пустую строку
                    # Создаем простой slug на основе названия
                    slug = cat_data['name'].lower().replace(' ', '-').replace('ё', 'e').replace('й', 'y')
                    # Убираем все не-ASCII символы
                    import re
                    slug = re.sub(r'[^a-z0-9-]', '', slug)
                    if not slug:  # Если все еще пустой
                        slug = f"category-{cat_data['name'][:10].lower()}"
                
                cat_data['slug'] = slug
                
                category, created = Category.objects.get_or_create(
                    name=cat_data['name'],
                    defaults=cat_data
                )
                if created:
                    self.stdout.write(f'Создана категория: {category.name} (slug: {category.slug})')
                else:
                    self.stdout.write(f'Категория уже существует: {category.name} (slug: {category.slug})')
            except Exception as e:
                self.stdout.write(f'Ошибка при создании категории {cat_data["name"]}: {e}')
        
        # Создание тегов
        tags_data = [
            {'name': 'строительство', 'color': '#28a745'},
            {'name': 'ремонт', 'color': '#ffc107'},
            {'name': 'отделка', 'color': '#17a2b8'},
            {'name': 'электрика', 'color': '#dc3545'},
            {'name': 'сантехника', 'color': '#007bff'},
            {'name': 'вентиляция', 'color': '#6f42c1'},
            {'name': 'кондиционирование', 'color': '#fd7e14'},
            {'name': 'пожарная безопасность', 'color': '#e83e8c'},
            {'name': 'автоматизация', 'color': '#20c997'},
            {'name': 'энергоэффективность', 'color': '#28a745'},
            {'name': 'экология', 'color': '#20c997'},
            {'name': 'качество', 'color': '#ffc107'},
            {'name': 'инновации', 'color': '#6f42c1'},
            {'name': 'партнерство', 'color': '#17a2b8'},
            {'name': 'клиенты', 'color': '#007bff'}
        ]
        
        for tag_data in tags_data:
            try:
                # Создаем slug из названия
                slug = slugify(tag_data['name'])
                if not slug:  # Если slugify вернул пустую строку
                    # Создаем простой slug на основе названия
                    slug = tag_data['name'].lower().replace(' ', '-').replace('ё', 'e').replace('й', 'y')
                    # Убираем все не-ASCII символы
                    import re
                    slug = re.sub(r'[^a-z0-9-]', '', slug)
                    if not slug:  # Если все еще пустой
                        slug = f"tag-{tag_data['name'][:10].lower()}"
                
                tag_data['slug'] = slug
                
                tag, created = Tag.objects.get_or_create(
                    name=tag_data['name'],
                    defaults=tag_data
                )
                if created:
                    self.stdout.write(f'Создан тег: {tag.name} (slug: {tag.slug})')
                else:
                    self.stdout.write(f'Тег уже существует: {tag.name} (slug: {tag.slug})')
            except Exception as e:
                self.stdout.write(f'Ошибка при создании тега {tag_data["name"]}: {e}')
        
        # Создание настроек сайта
        settings, created = SiteSettings.objects.get_or_create(
            defaults={
                'site_name': 'ANTEXPRESS',
                'site_description': 'Строительная компания с многолетним опытом',
                'posts_per_page': 10,
                'allow_guest_comments': True,
                'moderate_comments': True,
                'email_notifications': True,
                'meta_keywords': 'строительство, ремонт, отделка, СМР, Иркутск',
                'meta_description': 'Строительная компания ANTEXPRESS - качественные услуги по строительству и ремонту в Иркутске'
            }
        )
        
        if created:
            self.stdout.write('Созданы настройки сайта')
        else:
            self.stdout.write('Настройки сайта уже существуют')
        
        self.stdout.write(
            self.style.SUCCESS('Настройка блога завершена успешно!')
        )
