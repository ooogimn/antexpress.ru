from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings
from decimal import Decimal
from participants.models import Organization, Employee
from supply.core.models import TMC, Warehouse
from production.models import СМР

"""Модель типа документа"""
class DocumentType(models.Model):
    name = models.CharField('Название типа', max_length=100)
    code = models.CharField('Код типа', max_length=10, unique=True)
    description = models.TextField('Описание', blank=True)
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Тип документа'
        verbose_name_plural = 'Типы документов'
        ordering = ['name']

    def __str__(self):
        return self.name

"""Модель документа движения ТМЦ"""
class Document(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('pending', 'На рассмотрении'),
        ('approved', 'Утвержден'),
        ('completed', 'Выполнен'),
        ('cancelled', 'Отменен'),
    ]

    document_type = models.ForeignKey(DocumentType, on_delete=models.CASCADE, verbose_name='Тип документа')
    number = models.CharField('Номер документа', max_length=50, unique=True)
    date = models.DateField('Дата документа')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Привязка к проекту СМР
    smr = models.ForeignKey(СМР, on_delete=models.CASCADE, verbose_name='Проект СМР', null=True, blank=True,
                           related_name='supply_documents')
    
    # Участники
    warehouse_from = models.ForeignKey(Warehouse, on_delete=models.CASCADE, verbose_name='Склад отправитель',
                                     related_name='outgoing_documents', null=True, blank=True)
    warehouse_to = models.ForeignKey(Warehouse, on_delete=models.CASCADE, verbose_name='Склад получатель',
                                   related_name='incoming_documents', null=True, blank=True)
    contractor = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Контрагент',
                                 null=True, blank=True)
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name='Сотрудник',
                               null=True, blank=True)
    
    # Утверждение
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                  verbose_name='Утвердил', related_name='supply_approved_documents')
    approved_at = models.DateTimeField('Дата утверждения', null=True, blank=True)
    
    # Дополнительная информация
    notes = models.TextField('Примечания', blank=True)
    file = models.FileField('Файл документа', upload_to='documents/', null=True, blank=True)
    
    # Системные поля
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал',
                                 related_name='supply_documents_created')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Документ'
        verbose_name_plural = 'Документы'
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.document_type.name} {self.number} от {self.date}"

"""Модель позиции документа"""
class DocumentItem(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, verbose_name='Документ', related_name='items')
    tmc = models.ForeignKey(TMC, on_delete=models.CASCADE, verbose_name='ТМЦ')
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=2,
                                 validators=[MinValueValidator(Decimal('0.01'))])
    price = models.DecimalField('Цена за единицу', max_digits=10, decimal_places=2,
                              validators=[MinValueValidator(Decimal('0.01'))])
    total_amount = models.DecimalField('Общая сумма', max_digits=15, decimal_places=2,
                                     validators=[MinValueValidator(Decimal('0.01'))])
    notes = models.TextField('Примечания', blank=True)

    class Meta:
        verbose_name = 'Позиция документа'
        verbose_name_plural = 'Позиции документов'
        ordering = ['document', 'tmc']

    def __str__(self):
        return f"{self.document.number} - {self.tmc.name} ({self.quantity})"

    def save(self, *args, **kwargs):
        # Автоматический расчет общей суммы
        self.total_amount = self.quantity * self.price
        super().save(*args, **kwargs)

"""Модель ТМЦ у контрагента"""
class ContractorTMC(models.Model):
    contractor = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Контрагент')
    tmc = models.ForeignKey(TMC, on_delete=models.CASCADE, verbose_name='ТМЦ')
    price = models.DecimalField('Цена', max_digits=10, decimal_places=2, default=Decimal('0.00'),
                              validators=[MinValueValidator(Decimal('0.01'))])
    availability = models.BooleanField('Доступен', default=True)
    delivery_time = models.PositiveIntegerField('Срок поставки (дни)', default=1)
    notes = models.TextField('Примечания', blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'ТМЦ у контрагента'
        verbose_name_plural = 'ТМЦ у контрагентов'
        ordering = ['-created_at']
        unique_together = ['contractor', 'tmc']

    def __str__(self):
        return f"{self.contractor.name} - {self.tmc.name} ({self.price})"
