from django.db import models
from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey

"""Модель отчета"""
class Report(models.Model):
    TYPE_CHOICES = [
        ('stock', 'Складские остатки'),
        ('movement', 'Движение ТМЦ'),
        ('suppliers', 'Поставщики'),
        ('requests', 'Заявки'),
        ('deliveries', 'Доставки'),
        ('financial', 'Финансовый'),
        ('custom', 'Пользовательский'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('generating', 'Генерируется'),
        ('completed', 'Готов'),
        ('failed', 'Ошибка'),
    ]
    
    name = models.CharField('Название отчета', max_length=200)
    description = models.TextField('Описание', blank=True)
    report_type = models.CharField('Тип отчета', max_length=20, choices=TYPE_CHOICES)
    
    # Параметры отчета
    parameters = models.JSONField('Параметры', default=dict, blank=True)
    
    # Статус и результат
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='pending')
    result_data = models.JSONField('Данные результата', default=dict, blank=True)
    file = models.FileField('Файл отчета', upload_to='reports/', blank=True, null=True)
    
    # Временные метки
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    generated_at = models.DateTimeField('Дата генерации', null=True, blank=True)
    
    # Создатель
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, 
                                 verbose_name='Создал', related_name='supply_reports_created')

    class Meta:
        verbose_name = 'Отчет'
        verbose_name_plural = 'Отчеты'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.get_report_type_display()})"

"""Модель дашборда"""
class Dashboard(models.Model):
    name = models.CharField('Название дашборда', max_length=200)
    description = models.TextField('Описание', blank=True)
    is_default = models.BooleanField('По умолчанию', default=False)
    is_active = models.BooleanField('Активен', default=True)
    
    # Конфигурация
    layout = models.JSONField('Макет', default=dict, blank=True)
    
    # Временные метки
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    # Создатель
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, 
                                 verbose_name='Создал', related_name='supply_dashboards_created')

    class Meta:
        verbose_name = 'Дашборд'
        verbose_name_plural = 'Дашборды'
        ordering = ['name']

    def __str__(self):
        return self.name

"""Модель виджета дашборда"""
class DashboardWidget(models.Model):
    WIDGET_TYPE_CHOICES = [
        ('chart', 'График'),
        ('table', 'Таблица'),
        ('metric', 'Метрика'),
        ('list', 'Список'),
    ]
    
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, verbose_name='Дашборд', related_name='widgets')
    name = models.CharField('Название виджета', max_length=200)
    widget_type = models.CharField('Тип виджета', max_length=20, choices=WIDGET_TYPE_CHOICES)
    
    # Позиционирование
    position = models.PositiveIntegerField('Позиция', default=0)
    size = models.CharField('Размер', max_length=20, default='medium')
    
    # Конфигурация
    configuration = models.JSONField('Конфигурация', default=dict, blank=True)
    data_source = models.CharField('Источник данных', max_length=100, blank=True)
    
    # Статус
    is_active = models.BooleanField('Активен', default=True)

    class Meta:
        verbose_name = 'Виджет дашборда'
        verbose_name_plural = 'Виджеты дашбордов'
        ordering = ['dashboard', 'position']

    def __str__(self):
        return f"{self.dashboard.name} - {self.name}"

"""Модель расписания отчета"""
class ReportSchedule(models.Model):
    FREQUENCY_CHOICES = [
        ('once', 'Однократно'),
        ('daily', 'Ежедневно'),
        ('weekly', 'Еженедельно'),
        ('monthly', 'Ежемесячно'),
        ('quarterly', 'Ежеквартально'),
        ('yearly', 'Ежегодно'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Активно'),
        ('paused', 'Приостановлено'),
        ('completed', 'Завершено'),
        ('failed', 'Ошибка'),
    ]
    
    name = models.CharField('Название расписания', max_length=200)
    report = models.ForeignKey(Report, on_delete=models.CASCADE, verbose_name='Отчет', related_name='schedules')
    
    # Расписание
    frequency = models.CharField('Частота', max_length=20, choices=FREQUENCY_CHOICES)
    start_date = models.DateTimeField('Дата начала')
    end_date = models.DateTimeField('Дата окончания', null=True, blank=True)
    next_run = models.DateTimeField('Следующий запуск', null=True, blank=True)
    
    # Получатели
    recipients = models.ManyToManyField(settings.AUTH_USER_MODEL, verbose_name='Получатели', blank=True)
    
    # Статус
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Временные метки
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    last_run = models.DateTimeField('Последний запуск', null=True, blank=True)

    class Meta:
        verbose_name = 'Расписание отчета'
        verbose_name_plural = 'Расписания отчетов'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.get_frequency_display()})"

"""Модель выполнения отчета"""
class ReportExecution(models.Model):
    STATUS_CHOICES = [
        ('started', 'Запущен'),
        ('completed', 'Завершен'),
        ('failed', 'Ошибка'),
        ('cancelled', 'Отменен'),
    ]
    
    report = models.ForeignKey(Report, on_delete=models.CASCADE, verbose_name='Отчет', related_name='executions')
    schedule = models.ForeignKey(ReportSchedule, on_delete=models.CASCADE, verbose_name='Расписание', 
                               related_name='executions', null=True, blank=True)
    
    # Статус выполнения
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='started')
    
    # Временные метки
    started_at = models.DateTimeField('Время запуска', auto_now_add=True)
    completed_at = models.DateTimeField('Время завершения', null=True, blank=True)
    
    # Результат
    result_file = models.FileField('Файл результата', upload_to='report_executions/', blank=True, null=True)
    error_message = models.TextField('Сообщение об ошибке', blank=True)
    
    # Метрики
    records_processed = models.PositiveIntegerField('Обработано записей', default=0)

    class Meta:
        verbose_name = 'Выполнение отчета'
        verbose_name_plural = 'Выполнения отчетов'
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.report.name} - {self.started_at}"

    @property
    def duration(self):
        """Длительность выполнения"""
        if self.completed_at and self.started_at:
            return self.completed_at - self.started_at
        return None
