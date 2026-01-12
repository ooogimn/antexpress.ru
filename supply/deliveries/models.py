from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings
from decimal import Decimal
from participants.models import Organization
from supply.core.models import TMC, Warehouse
from production.models import СМР

"""Модель доставки"""
class Delivery(models.Model):
    STATUS_CHOICES = [
        ('planned', 'Запланирована'),
        ('in_transit', 'В пути'),
        ('delivered', 'Доставлена'),
        ('cancelled', 'Отменена'),
    ]
    
    DELIVERY_TYPE_CHOICES = [
        ('incoming', 'Входящая'),
        ('outgoing', 'Исходящая'),
    ]
    
    number = models.CharField('Номер доставки', max_length=50, unique=True)
    delivery_type = models.CharField('Тип доставки', max_length=20, choices=DELIVERY_TYPE_CHOICES)
    contractor = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Поставщик/Получатель')
    
    # Привязка к проекту СМР
    smr = models.ForeignKey(СМР, on_delete=models.CASCADE, verbose_name='Проект СМР', null=True, blank=True,
                           related_name='supply_deliveries')
    
    # Склады
    warehouse_from = models.ForeignKey(Warehouse, on_delete=models.CASCADE, verbose_name='Склад отправитель', 
                                      related_name='outgoing_deliveries', null=True, blank=True)
    warehouse_to = models.ForeignKey(Warehouse, on_delete=models.CASCADE, verbose_name='Склад получатель', 
                                    related_name='incoming_deliveries', null=True, blank=True)
    
    # Сроки
    planned_date = models.DateField('Планируемая дата доставки')
    actual_date = models.DateField('Фактическая дата доставки', null=True, blank=True)
    
    # Статус
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='planned')
    
    # Транспорт
    vehicle_info = models.CharField('Информация о транспорте', max_length=200, blank=True)
    driver_info = models.CharField('Информация о водителе', max_length=200, blank=True)
    
    # Дополнительная информация
    notes = models.TextField('Примечания', blank=True)
    total_amount = models.DecimalField('Общая сумма', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    
    # Системные поля
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', 
                                  related_name='supply_deliveries_created')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        verbose_name = 'Доставка'
        verbose_name_plural = 'Доставки'
        ordering = ['-planned_date', '-created_at']

    def __str__(self):
        return f"{self.number} - {self.contractor.name} ({self.planned_date})"

    def save(self, *args, **kwargs):
        # Автоматический расчет общей суммы
        if self.pk:
            total = self.items.aggregate(
                total=models.Sum('total_amount')
            )['total'] or Decimal('0.00')
            self.total_amount = total
        super().save(*args, **kwargs)

"""Модель позиции доставки"""
class DeliveryItem(models.Model):
    delivery = models.ForeignKey(Delivery, on_delete=models.CASCADE, verbose_name='Доставка', related_name='items')
    tmc = models.ForeignKey(TMC, on_delete=models.CASCADE, verbose_name='ТМЦ')
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=2, 
                                 validators=[MinValueValidator(Decimal('0.01'))])
    unit_price = models.DecimalField('Цена за единицу', max_digits=10, decimal_places=2, 
                                   validators=[MinValueValidator(Decimal('0.01'))])
    total_amount = models.DecimalField('Общая сумма', max_digits=15, decimal_places=2, 
                                     validators=[MinValueValidator(Decimal('0.01'))])
    notes = models.TextField('Примечания', blank=True)

    class Meta:
        verbose_name = 'Позиция доставки'
        verbose_name_plural = 'Позиции доставок'
        ordering = ['delivery', 'tmc']

    def __str__(self):
        return f"{self.delivery.number} - {self.tmc.name} ({self.quantity})"

    def save(self, *args, **kwargs):
        # Автоматический расчет общей суммы
        self.total_amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)

"""Модель УПД"""
class UPD(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('sent', 'Отправлен'),
        ('received', 'Получен'),
        ('cancelled', 'Отменен'),
    ]
    
    number = models.CharField('Номер УПД', max_length=50, unique=True)
    delivery = models.ForeignKey(Delivery, on_delete=models.CASCADE, verbose_name='Доставка', related_name='upds')
    contractor = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Контрагент')
    
    # Привязка к проекту СМР
    smr = models.ForeignKey(СМР, on_delete=models.CASCADE, verbose_name='Проект СМР', null=True, blank=True,
                           related_name='supply_upds')
    
    # Даты
    document_date = models.DateField('Дата документа')
    shipment_date = models.DateField('Дата отгрузки', null=True, blank=True)
    
    # Статус
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Суммы
    subtotal = models.DecimalField('Сумма без НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    vat_amount = models.DecimalField('Сумма НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField('Общая сумма', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    
    # Дополнительная информация
    notes = models.TextField('Примечания', blank=True)
    file = models.FileField('Файл УПД', upload_to='upds/', blank=True, null=True)
    
    # Системные поля
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', 
                                  related_name='supply_upds_created')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'УПД'
        verbose_name_plural = 'УПД'
        ordering = ['-document_date', '-created_at']

    def __str__(self):
        return f"УПД {self.number} от {self.document_date}"

    def save(self, *args, **kwargs):
        # Автоматический расчет сумм
        if self.pk:
            subtotal = self.items.aggregate(
                total=models.Sum('total_amount')
            )['total'] or Decimal('0.00')
            self.subtotal = subtotal
            self.vat_amount = subtotal * Decimal('0.20')  # НДС 20%
            self.total_amount = self.subtotal + self.vat_amount
        super().save(*args, **kwargs)

"""Модель позиции УПД"""
class UPDItem(models.Model):
    upd = models.ForeignKey(UPD, on_delete=models.CASCADE, verbose_name='УПД', related_name='items')
    tmc = models.ForeignKey(TMC, on_delete=models.CASCADE, verbose_name='ТМЦ')
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=2, 
                                 validators=[MinValueValidator(Decimal('0.01'))])
    unit_price = models.DecimalField('Цена за единицу', max_digits=10, decimal_places=2, 
                                   validators=[MinValueValidator(Decimal('0.01'))])
    total_amount = models.DecimalField('Общая сумма', max_digits=15, decimal_places=2, 
                                     validators=[MinValueValidator(Decimal('0.01'))])
    notes = models.TextField('Примечания', blank=True)

    class Meta:
        verbose_name = 'Позиция УПД'
        verbose_name_plural = 'Позиции УПД'
        ordering = ['upd', 'tmc']

    def __str__(self):
        return f"{self.upd.number} - {self.tmc.name} ({self.quantity})"

    def save(self, *args, **kwargs):
        # Автоматический расчет общей суммы
        self.total_amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)