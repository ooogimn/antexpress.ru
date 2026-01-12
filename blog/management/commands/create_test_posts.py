from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from blog.models import Post, Category, Tag
from django.utils import timezone

User = get_user_model()

class Command(BaseCommand):
    help = 'Создает тестовые посты для блога'

    def handle(self, *args, **options):
        self.stdout.write('Создание тестовых постов...')
        
        # Получаем или создаем пользователя
        user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            user.set_password('admin123')
            user.save()
            self.stdout.write(f'Создан пользователь: {user.username}')
        
        # Получаем категории
        try:
            news_category = Category.objects.get(name='Новости компании')
            projects_category = Category.objects.get(name='Технологии')
            general_category = Category.objects.get(name='Вакансии')
        except Category.DoesNotExist:
            self.stdout.write('Категории не найдены. Сначала запустите команду setup_blog')
            return
        
        # Получаем теги
        try:
            construction_tag = Tag.objects.get(name='автоматизация')
            smr_tag = Tag.objects.get(name='инновации')
            company_tag = Tag.objects.get(name='качество')
        except Tag.DoesNotExist:
            self.stdout.write('Теги не найдены. Сначала запустите команду setup_blog')
            return
        
        # Создаем тестовые посты
        posts_data = [
            {
                'title': 'Завершен первый этап строительства жилого комплекса',
                'excerpt': 'Успешно завершен первый этап строительства жилого комплекса "Солнечный" в центре города.',
                'content': '''
                <p>Мы рады сообщить об успешном завершении первого этапа строительства жилого комплекса "Солнечный". 
                Проект включает в себя современные технологии строительства и экологичные материалы.</p>
                
                <h3>Основные достижения:</h3>
                <ul>
                    <li>Заложен фундамент всех корпусов</li>
                    <li>Возведены стены первого этажа</li>
                    <li>Проведены коммуникации</li>
                    <li>Установлены лифты</li>
                </ul>
                
                <p>Следующий этап планируется завершить к концу года.</p>
                ''',
                'category': projects_category,
                'post_type': 'project_update',
                'status': 'published',
                'tags': [construction_tag, smr_tag]
            },
            {
                'title': 'Новые вакансии в строительной компании',
                'excerpt': 'Открыты вакансии для опытных специалистов в области строительства и проектирования.',
                'content': '''
                <h3>Открытые вакансии:</h3>
                
                <h4>Инженер-строитель</h4>
                <p>Требования: высшее образование, опыт работы от 3 лет, знание СНиП и ГОСТ.</p>
                
                <h4>Мастер строительных работ</h4>
                <p>Требования: опыт работы от 5 лет, умение читать чертежи, опыт руководства бригадой.</p>
                
                <h4>Проектировщик</h4>
                <p>Требования: высшее образование, знание AutoCAD, опыт проектирования от 2 лет.</p>
                
                <p>Отправляйте резюме на email: hr@antexpress.ru</p>
                ''',
                'category': general_category,
                'post_type': 'vacancy',
                'status': 'published',
                'tags': [company_tag]
            },
            {
                'title': 'Компания получила награду "Лучший застройщик года"',
                'excerpt': 'Наша компания удостоена престижной награды в области строительства.',
                'content': '''
                <p>Мы гордимся тем, что наша компания получила награду "Лучший застройщик года" 
                на ежегодной церемонии вручения премий строительной отрасли.</p>
                
                <h3>Критерии оценки:</h3>
                <ul>
                    <li>Качество выполненных работ</li>
                    <li>Соблюдение сроков</li>
                    <li>Инновационные решения</li>
                    <li>Экологичность проектов</li>
                </ul>
                
                <p>Эта награда подтверждает наш высокий профессионализм и стремление к качеству.</p>
                ''',
                'category': general_category,
                'post_type': 'achievement',
                'status': 'published',
                'tags': [company_tag, construction_tag]
            },
            {
                'title': 'Новые технологии в строительстве',
                'excerpt': 'Внедряем современные технологии для повышения качества и скорости строительства.',
                'content': '''
                <p>Наша компания активно внедряет новые технологии в строительный процесс:</p>
                
                <h3>Инновации:</h3>
                <ul>
                    <li>3D-печать элементов зданий</li>
                    <li>Умные системы мониторинга</li>
                    <li>Экологичные материалы</li>
                    <li>Автоматизация процессов</li>
                </ul>
                
                <p>Эти технологии позволяют нам строить быстрее, качественнее и экологичнее.</p>
                ''',
                'category': news_category,
                'post_type': 'news',
                'status': 'published',
                'tags': [construction_tag, smr_tag]
            },
            {
                'title': 'Планы развития компании на 2025 год',
                'excerpt': 'Анонсируем планы развития и новые проекты компании на предстоящий год.',
                'content': '''
                <h3>Планы на 2025 год:</h3>
                
                <h4>Новые проекты:</h4>
                <ul>
                    <li>Жилой комплекс "Весенний" - 500 квартир</li>
                    <li>Бизнес-центр "Антэкспресс Плаза"</li>
                    <li>Школьный комплекс на 1200 мест</li>
                </ul>
                
                <h4>Развитие:</h4>
                <ul>
                    <li>Расширение штата на 50 человек</li>
                    <li>Открытие новых офисов в регионах</li>
                    <li>Внедрение BIM-технологий</li>
                </ul>
                
                <p>Мы уверены, что 2025 год будет годом новых достижений и роста!</p>
                ''',
                'category': news_category,
                'post_type': 'news',
                'status': 'published',
                'tags': [company_tag, construction_tag]
            }
        ]
        
        created_posts = 0
        for post_data in posts_data:
            # Проверяем, существует ли уже пост с таким заголовком
            if not Post.objects.filter(title=post_data['title']).exists():
                # Генерируем уникальный slug
                from django.utils.text import slugify
                base_slug = slugify(post_data['title'])
                if not base_slug:
                    # Создаем простой slug без кириллических символов
                    import re
                    simple_title = post_data['title'].lower()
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
                        base_slug = f"post-{len(post_data['title'])}"
                
                # Проверяем уникальность slug
                slug = base_slug
                counter = 1
                while Post.objects.filter(slug=slug).exists():
                    slug = f"{base_slug}-{counter}"
                    counter += 1
                
                post = Post.objects.create(
                    title=post_data['title'],
                    slug=slug,
                    excerpt=post_data['excerpt'],
                    content=post_data['content'],
                    author=user,
                    category=post_data['category'],
                    post_type=post_data['post_type'],
                    status=post_data['status'],
                    published_at=timezone.now()
                )
                
                # Добавляем теги
                post.tags.set(post_data['tags'])
                
                created_posts += 1
                self.stdout.write(f'Создан пост: {post.title} (slug: {post.slug})')
            else:
                self.stdout.write(f'Пост уже существует: {post_data["title"]}')
        
        self.stdout.write(
            self.style.SUCCESS(f'Успешно создано {created_posts} тестовых постов!')
        )
