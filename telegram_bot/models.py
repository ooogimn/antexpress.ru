from django.db import models
from django.conf import settings
from production.models import WorkOrder, MaterialRequest, MaterialConsumption, WorkProgress


class TelegramUser(models.Model):
    """Модель пользователя телеграм бота"""
    user_id = models.BigIntegerField('ID пользователя Telegram', unique=True)
    username = models.CharField('Имя пользователя', max_length=100, blank=True)
    first_name = models.CharField('Имя', max_length=100, blank=True)
    last_name = models.CharField('Фамилия', max_length=100, blank=True)
    django_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Пользователь Django')
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Дата регистрации', auto_now_add=True)
    last_activity = models.DateTimeField('Последняя активность', auto_now=True)
    
    class Meta:
        verbose_name = 'Пользователь Telegram'
        verbose_name_plural = 'Пользователи Telegram'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} (@{self.username})"


class BotCommand(models.Model):
    """Модель команд бота"""
    name = models.CharField('Название команды', max_length=50, unique=True)
    description = models.TextField('Описание команды')
    handler_function = models.CharField('Функция обработчик', max_length=100)
    is_active = models.BooleanField('Активна', default=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Команда бота'
        verbose_name_plural = 'Команды бота'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class BotNotification(models.Model):
    """Модель уведомлений бота"""
    NOTIFICATION_TYPES = [
        ('work_order_update', 'Обновление наряда'),
        ('material_request', 'Новая заявка на материалы'),
        ('material_consumption', 'Расход материалов'),
        ('work_progress', 'Прогресс работ'),
        ('low_stock', 'Низкий запас материалов'),
        ('system', 'Системное уведомление'),
    ]
    
    user = models.ForeignKey(TelegramUser, on_delete=models.CASCADE, verbose_name='Пользователь')
    notification_type = models.CharField('Тип уведомления', max_length=30, choices=NOTIFICATION_TYPES)
    title = models.CharField('Заголовок', max_length=200)
    message = models.TextField('Сообщение')
    related_object_id = models.IntegerField('ID связанного объекта', null=True, blank=True)
    related_object_type = models.CharField('Тип связанного объекта', max_length=50, blank=True)
    is_sent = models.BooleanField('Отправлено', default=False)
    sent_at = models.DateTimeField('Дата отправки', null=True, blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Уведомление бота'
        verbose_name_plural = 'Уведомления бота'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user}"


class BotSession(models.Model):
    """Модель сессии бота для хранения состояния пользователя"""
    user = models.ForeignKey(TelegramUser, on_delete=models.CASCADE, verbose_name='Пользователь')
    current_state = models.CharField('Текущее состояние', max_length=100, blank=True)
    context_data = models.JSONField('Данные контекста', default=dict, blank=True)
    last_activity = models.DateTimeField('Последняя активность', auto_now=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Сессия бота'
        verbose_name_plural = 'Сессии бота'
        unique_together = ['user']
    
    def __str__(self):
        return f"Сессия {self.user} - {self.current_state}" 