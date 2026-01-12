from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()
from django.utils import timezone
from datetime import timedelta
from supply.notifications.models import ActivityLog


class Command(BaseCommand):
    help = 'Создает тестовые записи в журнале событий для демонстрации'

    def handle(self, *args, **options):
        # Получаем первого пользователя или создаем тестового
        user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        
        if created:
            user.set_password('admin')
            user.save()
            self.stdout.write(f'Создан тестовый пользователь: {user.username}')
        
        # Создаем тестовые записи
        activities_data = [
            {
                'event_type': 'project_created',
                'title': 'Создан новый проект СМР',
                'description': 'Жилой комплекс "Солнечный" - 5 этажей, 50 квартир',
                'priority': 'high',
                'user': user,
                'created_at': timezone.now() - timedelta(hours=2)
            },
            {
                'event_type': 'work_order_created',
                'title': 'Создан наряд на работы',
                'description': 'Фундаментные работы - армирование и бетонирование',
                'priority': 'normal',
                'user': user,
                'created_at': timezone.now() - timedelta(hours=4)
            },
            {
                'event_type': 'material_requested',
                'title': 'Заявка на материалы',
                'description': 'Цемент М500 - 50 тонн, арматура А500 - 10 тонн',
                'priority': 'urgent',
                'user': user,
                'created_at': timezone.now() - timedelta(hours=6)
            },
            {
                'event_type': 'document_created',
                'title': 'Создан документ',
                'description': 'Акт выполненных работ по фундаменту',
                'priority': 'normal',
                'user': user,
                'created_at': timezone.now() - timedelta(hours=8)
            },
            {
                'event_type': 'system_notification',
                'title': 'Системное уведомление',
                'description': 'Запущена автоматическая проверка остатков материалов',
                'priority': 'low',
                'user': None,
                'created_at': timezone.now() - timedelta(hours=12)
            }
        ]
        
        created_count = 0
        for activity_data in activities_data:
            activity, created = ActivityLog.objects.get_or_create(
                title=activity_data['title'],
                created_at=activity_data['created_at'],
                defaults=activity_data
            )
            if created:
                created_count += 1
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Успешно создано {created_count} тестовых записей в журнале событий'
            )
        )
        
        # Показываем статистику
        total_activities = ActivityLog.objects.count()
        self.stdout.write(f'Всего записей в журнале: {total_activities}')
        
        # Показываем последние записи
        recent_activities = ActivityLog.objects.order_by('-created_at')[:3]
        self.stdout.write('\nПоследние 3 записи:')
        for activity in recent_activities:
            self.stdout.write(
                f'- {activity.created_at.strftime("%d.%m.%Y %H:%M")}: '
                f'{activity.title} ({activity.get_event_type_display()})'
            )
