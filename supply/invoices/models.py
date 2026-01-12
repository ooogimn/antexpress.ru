from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
from participants.models import Organization
from supply.core.models import TMC
from production.models import СМР

"""Модель счета на оплату"""
class Invoice(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('sent', 'Отправлен'),
        ('paid', 'Оплачен'),
        ('overdue', 'Просрочен'),
        ('cancelled', 'Отменен'),
    ]
    
    number = models.CharField('Номер счета', max_length=50, unique=True)
    contractor = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Поставщик', 
                                  related_name='supply_invoices')
    
    # Привязка к проекту СМР
    smr = models.ForeignKey(СМР, on_delete=models.CASCADE, verbose_name='Проект СМР', null=True, blank=True,
                           related_name='supply_invoices')
    
    invoice_date = models.DateField('Дата счета', default=timezone.now)
    due_date = models.DateField('Срок оплаты')
    
    # Суммы
    subtotal = models.DecimalField('Сумма без НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    vat_amount = models.DecimalField('Сумма НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField('Общая сумма', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    
    # Статус
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Дополнительная информация
    notes = models.TextField('Примечания', blank=True)
    file = models.FileField('Файл счета', upload_to='invoices/', blank=True, null=True)
    
    # Системные поля
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', 
                                  related_name='supply_invoices_created')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        verbose_name = 'Счет'
        verbose_name_plural = 'Счета'
        ordering = ['-invoice_date', '-created_at']

    def __str__(self):
        return f"Счет {self.number} от {self.invoice_date}"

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

"""Модель позиции счета"""
class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, verbose_name='Счет', related_name='items')
    tmc = models.ForeignKey(TMC, on_delete=models.CASCADE, verbose_name='ТМЦ')
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=2, 
                                 validators=[MinValueValidator(Decimal('0.01'))])
    unit_price = models.DecimalField('Цена за единицу', max_digits=10, decimal_places=2, 
                                   validators=[MinValueValidator(Decimal('0.01'))])
    total_amount = models.DecimalField('Общая сумма', max_digits=15, decimal_places=2, 
                                     validators=[MinValueValidator(Decimal('0.01'))])
    notes = models.TextField('Примечания', blank=True)

    class Meta:
        verbose_name = 'Позиция счета'
        verbose_name_plural = 'Позиции счетов'
        ordering = ['invoice', 'tmc']

    def __str__(self):
        return f"{self.invoice.number} - {self.tmc.name} ({self.quantity})"

    def save(self, *args, **kwargs):
        # Автоматический расчет общей суммы
        self.total_amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)

"""Модель платежа"""
class Payment(models.Model):
    PAYMENT_TYPE_CHOICES = [
        ('cash', 'Наличные'),
        ('bank_transfer', 'Банковский перевод'),
        ('card', 'Банковская карта'),
        ('other', 'Другое'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('completed', 'Выполнен'),
        ('cancelled', 'Отменен'),
        ('failed', 'Ошибка'),
    ]
    
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, verbose_name='Счет', related_name='payments')
    amount = models.DecimalField('Сумма платежа', max_digits=15, decimal_places=2, 
                               validators=[MinValueValidator(Decimal('0.01'))])
    payment_type = models.CharField('Тип платежа', max_length=20, choices=PAYMENT_TYPE_CHOICES)
    payment_date = models.DateField('Дата платежа', default=timezone.now)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Дополнительная информация
    reference_number = models.CharField('Номер платежного поручения', max_length=50, blank=True)
    notes = models.TextField('Примечания', blank=True)
    
    # Системные поля
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', 
                                  related_name='supply_payments_created')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Платеж'
        verbose_name_plural = 'Платежи'
        ordering = ['-payment_date', '-created_at']

    def __str__(self):
        return f"Платеж {self.amount} по счету {self.invoice.number}"

"""Модель графика платежей"""
class PaymentSchedule(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, verbose_name='Счет', related_name='payment_schedule')
    due_date = models.DateField('Дата платежа')
    amount = models.DecimalField('Сумма к оплате', max_digits=15, decimal_places=2, 
                               validators=[MinValueValidator(Decimal('0.01'))])
    is_paid = models.BooleanField('Оплачен', default=False)
    paid_amount = models.DecimalField('Оплаченная сумма', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    notes = models.TextField('Примечания', blank=True)

    class Meta:
        verbose_name = 'График платежей'
        verbose_name_plural = 'Графики платежей'
        ordering = ['due_date']

    def __str__(self):
        status = "Оплачен" if self.is_paid else "Ожидает"
        return f"{self.invoice.number} - {self.due_date} ({self.amount}, {status})"

    @property
    def remaining_amount(self):
        """Оставшаяся сумма к оплате"""
        return self.amount - self.paid_amount