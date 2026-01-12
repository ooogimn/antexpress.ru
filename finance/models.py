from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from decimal import Decimal
from production.models import СМР, WorkOrder
from participants.models import Organization

"""Модель бюджета проекта"""
class Budget(models.Model):
    project = models.ForeignKey(СМР, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='СМР')
    name = models.CharField('Название бюджета', max_length=200)
    description = models.TextField('Описание', blank=True)
    total_amount = models.DecimalField('Общая сумма', max_digits=15, decimal_places=2, 
                                      validators=[MinValueValidator(Decimal('0.01'))])
    spent_amount = models.DecimalField('Потраченная сумма', max_digits=15, decimal_places=2, 
                                      default=Decimal('0.00'))
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Бюджет'
        verbose_name_plural = 'Бюджеты'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.project.name}"
    
    @property
    def remaining_amount(self):
        return self.total_amount - self.spent_amount
    
    @property
    def spent_percentage(self):
        if self.total_amount > 0:
            return (self.spent_amount / self.total_amount) * 100
        return 0

"""Модель счета"""
class Invoice(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('sent', 'Отправлен'),
        ('paid', 'Оплачен'),
        ('overdue', 'Просрочен'),
        ('cancelled', 'Отменен'),
    ]
    
    number = models.CharField('Номер счета', max_length=50, unique=True)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Контрагент')
    project = models.ForeignKey(СМР, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='СМР')
    work_order = models.ForeignKey(WorkOrder, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Наряд на работу')
    amount = models.DecimalField('Сумма', max_digits=15, decimal_places=2, 
                                validators=[MinValueValidator(Decimal('0.01'))])
    tax_amount = models.DecimalField('Сумма НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField('Итого с НДС', max_digits=15, decimal_places=2, 
                                      validators=[MinValueValidator(Decimal('0.01'))])
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='draft')
    issue_date = models.DateField('Дата выставления')
    due_date = models.DateField('Дата оплаты')
    paid_date = models.DateField('Дата оплаты', null=True, blank=True)
    description = models.TextField('Описание работ/услуг')
    notes = models.TextField('Примечания', blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Счет'
        verbose_name_plural = 'Счета'
        ordering = ['-issue_date']
    
    def __str__(self):
        return f"{self.number} - {self.organization.name}"

"""Модель платежа"""
class Payment(models.Model):
    PAYMENT_TYPES = [
        ('incoming', 'Входящий'),
        ('outgoing', 'Исходящий'),
    ]
    
    PAYMENT_METHODS = [
        ('cash', 'Наличные'),
        ('bank_transfer', 'Банковский перевод'),
        ('card', 'Банковская карта'),
        ('check', 'Чек'),
    ]
    
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, verbose_name='Счет', null=True, blank=True)
    payment_type = models.CharField('Тип платежа', max_length=20, choices=PAYMENT_TYPES)
    payment_method = models.CharField('Способ оплаты', max_length=20, choices=PAYMENT_METHODS)
    amount = models.DecimalField('Сумма', max_digits=15, decimal_places=2, 
                                validators=[MinValueValidator(Decimal('0.01'))])
    payment_date = models.DateField('Дата платежа')
    description = models.TextField('Описание')
    reference_number = models.CharField('Номер документа', max_length=100, blank=True)
    notes = models.TextField('Примечания', blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Платеж'
        verbose_name_plural = 'Платежи'
        ordering = ['-payment_date']
    
    def __str__(self):
        return f"{self.payment_type} - {self.amount} - {self.payment_date}"

"""Модель расхода"""
class Expense(models.Model):
    EXPENSE_CATEGORIES = [
        ('materials', 'Материалы'),
        ('equipment', 'Оборудование'),
        ('services', 'Услуги'),
        ('salary', 'Зарплата'),
        ('rent', 'Аренда'),
        ('utilities', 'Коммунальные услуги'),
        ('transport', 'Транспорт'),
        ('other', 'Прочее'),
    ]
    
    project = models.ForeignKey(СМР, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='СМР')
    work_order = models.ForeignKey(WorkOrder, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Наряд на работу')
    category = models.CharField('Категория', max_length=20, choices=EXPENSE_CATEGORIES)
    description = models.TextField('Описание')
    amount = models.DecimalField('Сумма', max_digits=15, decimal_places=2, 
                                validators=[MinValueValidator(Decimal('0.01'))])
    expense_date = models.DateField('Дата расхода')
    receipt_number = models.CharField('Номер чека', max_length=100, blank=True)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, 
                                   verbose_name='Утвердил', related_name='approved_expenses')
    notes = models.TextField('Примечания', blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Расход'
        verbose_name_plural = 'Расходы'
        ordering = ['-expense_date']
    
    def __str__(self):
        return f"{self.category} - {self.amount} - {self.expense_date}"

"""Модель документов КС-2, КС-3, КС-6 (акты выполненных работ)"""
class KSDocument(models.Model):
    DOCUMENT_TYPES = [
        ('ks2', 'КС-2 (Акт выполненных работ)'),
        ('ks3', 'КС-3 (Справка о стоимости выполненных работ)'),
        ('ks6', 'КС-6 (Журнал учета выполненных работ)'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('submitted', 'Представлен'),
        ('approved', 'Утвержден'),
        ('rejected', 'Отклонен'),
        ('archived', 'Архивирован'),
    ]
    
    document_type = models.CharField('Тип документа', max_length=10, choices=DOCUMENT_TYPES)
    number = models.CharField('Номер документа', max_length=50, unique=True)
    project = models.ForeignKey(СМР, on_delete=models.CASCADE, verbose_name='СМР')
    work_order = models.ForeignKey(WorkOrder, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Наряд на работу')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Подрядчик')
    
    # Связь с договором
    contract = models.ForeignKey(
        'lawyers.Contract', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='Договор',
        help_text='Связанный договор из приложения юристов'
    )
    
    # Финансовые показатели
    contract_amount = models.DecimalField('Сумма по договору', max_digits=15, decimal_places=2, 
                                         validators=[MinValueValidator(Decimal('0.01'))])
    completed_amount = models.DecimalField('Сумма выполненных работ', max_digits=15, decimal_places=2, 
                                          validators=[MinValueValidator(Decimal('0.01'))])
    tax_amount = models.DecimalField('Сумма НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField('Итого с НДС', max_digits=15, decimal_places=2, 
                                      validators=[MinValueValidator(Decimal('0.01'))])
    
    # Даты
    preparation_date = models.DateField('Дата составления')
    submission_date = models.DateField('Дата представления', null=True, blank=True)
    approval_date = models.DateField('Дата утверждения', null=True, blank=True)
    
    # Статус и описание
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='draft')
    description = models.TextField('Описание выполненных работ')
    scope_of_work = models.TextField('Объем выполненных работ', blank=True)
    notes = models.TextField('Примечания', blank=True)
    
    # Утверждение
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, 
                                   verbose_name='Утвердил', related_name='approved_ks_documents')
    rejection_reason = models.TextField('Причина отклонения', blank=True)
    
    # Создание и обновление
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Документ КС'
        verbose_name_plural = 'Документы КС'
        ordering = ['-preparation_date']
        unique_together = ['document_type', 'number']
    
    def __str__(self):
        return f"{self.get_document_type_display()} №{self.number} - {self.project.name}"
    
    @property
    def remaining_amount(self):
        """Остаток по договору"""
        return self.contract_amount - self.completed_amount
    
    @property
    def completion_percentage(self):
        """Процент выполнения работ"""
        if self.contract_amount > 0:
            return (self.completed_amount / self.contract_amount) * 100
        return 0
    
    def get_document_type_short(self):
        """Короткое название типа документа"""
        return dict(self.DOCUMENT_TYPES)[self.document_type] 