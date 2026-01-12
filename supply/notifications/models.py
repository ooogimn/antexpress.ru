from django.db import models
from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.utils import timezone

"""Модель уведомления"""
class Notification(models.Model):
    TYPE_CHOICES = [
        ('info', 'Информация'),
        ('success', 'Успех'),
        ('warning', 'Предупреждение'),
        ('error', 'Ошибка'),
        ('system', 'Системное'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Низкий'),
        ('normal', 'Обычный'),
        ('high', 'Высокий'),
        ('urgent', 'Срочный'),
    ]
    
    # Получатель
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Получатель', 
                                 related_name='notifications')
    
    # Тип и приоритет
    notification_type = models.CharField('Тип уведомления', max_length=20, choices=TYPE_CHOICES, default='info')
    priority = models.CharField('Приоритет', max_length=20, choices=PRIORITY_CHOICES, default='normal')
    
    # Содержание
    title = models.CharField('Заголовок', max_length=200)
    message = models.TextField('Сообщение')
    
    # Связанный объект (опционально)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Статус
    is_read = models.BooleanField('Прочитано', default=False)
    is_sent = models.BooleanField('Отправлено', default=False)
    
    # Время
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    read_at = models.DateTimeField('Дата прочтения', null=True, blank=True)
    sent_at = models.DateTimeField('Дата отправки', null=True, blank=True)
    
    # Дополнительные данные
    data = models.JSONField('Дополнительные данные', default=dict, blank=True)

    class Meta:
        verbose_name = 'Уведомление'
        verbose_name_plural = 'Уведомления'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.title} - {self.recipient.username}"

    def mark_as_read(self):
        """Отметить как прочитанное"""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=['is_read', 'read_at'])

    def mark_as_sent(self):
        """Отметить как отправленное"""
        if not self.is_sent:
            self.is_sent = True
            self.sent_at = timezone.now()
            self.save(update_fields=['is_sent', 'sent_at'])

"""Модель шаблона уведомления"""
class NotificationTemplate(models.Model):
    name = models.CharField('Название шаблона', max_length=200)
    subject = models.CharField('Тема', max_length=200)
    message = models.TextField('Сообщение')
    
    # Тип уведомления
    notification_type = models.CharField('Тип уведомления', max_length=20, 
                                       choices=Notification.TYPE_CHOICES, default='info')
    
    # Переменные шаблона
    variables = models.JSONField('Переменные', default=dict, blank=True)
    
    # Статус
    is_active = models.BooleanField('Активен', default=True)
    
    # Системные поля
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        verbose_name = 'Шаблон уведомления'
        verbose_name_plural = 'Шаблоны уведомлений'
        ordering = ['name']

    def __str__(self):
        return self.name

"""Модель правила уведомлений"""
class NotificationRule(models.Model):
    EVENT_CHOICES = [
        ('low_stock', 'Низкий остаток'),
        ('overdue_payment', 'Просроченный платеж'),
        ('delivery_status', 'Изменение статуса доставки'),
        ('document_approval', 'Требуется утверждение документа'),
        ('report_ready', 'Отчет готов'),
        ('custom', 'Пользовательское событие'),
    ]
    
    name = models.CharField('Название правила', max_length=200)
    event = models.CharField('Событие', max_length=20, choices=EVENT_CHOICES)
    template = models.ForeignKey(NotificationTemplate, on_delete=models.CASCADE, verbose_name='Шаблон')
    
    # Условия
    conditions = models.JSONField('Условия', default=dict, blank=True)
    
    # Получатели
    recipients = models.ManyToManyField(settings.AUTH_USER_MODEL, verbose_name='Получатели')
    
    # Статус
    is_active = models.BooleanField('Активно', default=True)
    
    # Системные поля
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Правило уведомлений'
        verbose_name_plural = 'Правила уведомлений'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_event_display()})"

"""Модель лога уведомлений"""
class NotificationLog(models.Model):
    CHANNEL_CHOICES = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('telegram', 'Telegram'),
        ('web', 'Веб-интерфейс'),
        ('push', 'Push-уведомление'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('sent', 'Отправлено'),
        ('delivered', 'Доставлено'),
        ('failed', 'Ошибка'),
        ('cancelled', 'Отменено'),
    ]
    
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE, verbose_name='Уведомление', 
                                    related_name='logs')
    channel = models.CharField('Канал', max_length=20, choices=CHANNEL_CHOICES)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Время отправки
    sent_at = models.DateTimeField('Время отправки', null=True, blank=True)
    delivered_at = models.DateTimeField('Время доставки', null=True, blank=True)
    
    # Ошибки
    error_message = models.TextField('Сообщение об ошибке', blank=True)
    
    # Дополнительные данные
    data = models.JSONField('Дополнительные данные', default=dict, blank=True)

    class Meta:
        verbose_name = 'Лог уведомления'
        verbose_name_plural = 'Логи уведомлений'
        ordering = ['-sent_at']

    def __str__(self):
        return f"{self.notification.title} - {self.get_channel_display()}"

"""Модель настроек уведомлений пользователя"""
class UserNotificationSettings(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Пользователь')
    
    # Каналы уведомлений
    email_enabled = models.BooleanField('Email уведомления', default=True)
    sms_enabled = models.BooleanField('SMS уведомления', default=False)
    telegram_enabled = models.BooleanField('Telegram уведомления', default=False)
    web_enabled = models.BooleanField('Веб-уведомления', default=True)
    push_enabled = models.BooleanField('Push-уведомления', default=False)
    
    # Типы уведомлений
    info_enabled = models.BooleanField('Информационные', default=True)
    success_enabled = models.BooleanField('Успех', default=True)
    warning_enabled = models.BooleanField('Предупреждения', default=True)
    error_enabled = models.BooleanField('Ошибки', default=True)
    system_enabled = models.BooleanField('Системные', default=True)
    
    # Частота
    frequency = models.CharField('Частота', max_length=20, choices=[
        ('immediate', 'Немедленно'),
        ('hourly', 'Ежечасно'),
        ('daily', 'Ежедневно'),
        ('weekly', 'Еженедельно'),
    ], default='immediate')
    
    # Время тишины
    quiet_hours_start = models.TimeField('Начало тишины', null=True, blank=True)
    quiet_hours_end = models.TimeField('Конец тишины', null=True, blank=True)

    class Meta:
        verbose_name = 'Настройки уведомлений пользователя'
        verbose_name_plural = 'Настройки уведомлений пользователей'

    def __str__(self):
        return f"Настройки уведомлений - {self.user.username}"

"""Модель журнала событий системы"""
class ActivityLog(models.Model):
    EVENT_TYPES = [
        ('project_created', 'Создан проект'),
        ('project_updated', 'Обновлен проект'),
        ('project_completed', 'Проект завершен'),
        ('work_order_created', 'Создан наряд'),
        ('work_order_updated', 'Обновлен наряд'),
        ('work_order_completed', 'Наряд завершен'),
        ('material_requested', 'Заявка на материалы'),
        ('material_delivered', 'Материалы доставлены'),
        ('document_created', 'Создан документ'),
        ('document_updated', 'Обновлен документ'),
        ('document_approved', 'Документ утвержден'),
        ('contract_created', 'Создан договор'),
        ('contract_signed', 'Договор подписан'),
        ('payment_received', 'Получен платеж'),
        ('invoice_issued', 'Выставлен счет'),
        ('user_login', 'Вход пользователя'),
        ('user_logout', 'Выход пользователя'),
        ('system_notification', 'Системное уведомление'),
        ('other', 'Другое'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Низкий'),
        ('normal', 'Обычный'),
        ('high', 'Высокий'),
        ('urgent', 'Срочный'),
    ]
    
    # Основная информация
    event_type = models.CharField('Тип события', max_length=30, choices=EVENT_TYPES)
    title = models.CharField('Заголовок события', max_length=200)
    description = models.TextField('Описание события', blank=True)
    priority = models.CharField('Приоритет', max_length=20, choices=PRIORITY_CHOICES, default='normal')
    
    # Пользователь, вызвавший событие
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, 
                            null=True, blank=True, verbose_name='Пользователь',
                            related_name='activities')
    
    # Связанный объект (опционально)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Дополнительные данные
    metadata = models.JSONField('Метаданные', default=dict, blank=True)
    
    # Временные метки
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Запись журнала событий'
        verbose_name_plural = 'Записи журнала событий'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['event_type']),
            models.Index(fields=['user']),
        ]
    
    def __str__(self):
        return f"{self.get_event_type_display()}: {self.title}"
    
    def get_time_ago(self):
        """Возвращает время, прошедшее с момента создания события"""
        from django.utils import timezone
        from datetime import timedelta
        
        now = timezone.now()
        diff = now - self.created_at
        
        if diff.days > 0:
            if diff.days == 1:
                return "вчера"
            elif diff.days < 7:
                return f"{diff.days} дня назад"
            else:
                return f"{diff.days} дней назад"
        elif diff.seconds >= 3600:
            hours = diff.seconds // 3600
            if hours == 1:
                return "час назад"
            elif hours < 5:
                return f"{hours} часа назад"
            else:
                return f"{hours} часов назад"
        elif diff.seconds >= 60:
            minutes = diff.seconds // 60
            if minutes == 1:
                return "минуту назад"
            elif minutes < 5:
                return f"{minutes} минуты назад"
            else:
                return f"{minutes} минут назад"
        else:
            return "только что"