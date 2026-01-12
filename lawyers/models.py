from django.db import models
from django.conf import settings
from django.utils import timezone
from production.models import СМР

"""Договоры"""
class Contract(models.Model):
    CONTRACT_TYPES = [
        ('supply', 'Поставка'),
        ('construction', 'Строительно-монтажные работы'),
        ('service', 'Услуги'),
        ('rent', 'Аренда'),
        ('other', 'Прочие'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('active', 'Действующий'),
        ('completed', 'Завершен'),
        ('terminated', 'Расторгнут'),
        ('expired', 'Истек'),
    ]
    
    title = models.CharField('Название договора', max_length=200)
    contract_type = models.CharField('Тип договора', max_length=20, choices=CONTRACT_TYPES)
    contract_number = models.CharField('Номер договора', max_length=50, unique=True)
    counterparty = models.CharField('Контрагент', max_length=200)
    counterparty_inn = models.CharField('ИНН контрагента', max_length=12, blank=True)
    counterparty_kpp = models.CharField('КПП контрагента', max_length=9, blank=True)
    
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания', null=True, blank=True)
    amount = models.DecimalField('Сумма договора', max_digits=15, decimal_places=2, null=True, blank=True)
    currency = models.CharField('Валюта', max_length=10, default='RUB', help_text='Введите код валюты (например: RUB, USD, EUR)')
    tax_rate = models.DecimalField('Налоговая ставка (%)', max_digits=5, decimal_places=2, null=True, blank=True, help_text='Процентная ставка НДС или другого налога')
    
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='draft')
    
    description = models.TextField('Описание', blank=True)
    terms = models.TextField('Условия договора', blank=True)
    notes = models.TextField('Примечания', blank=True)
    
    # Файл договора
    contract_file = models.FileField('Файл договора', upload_to='contracts/files/', blank=True, null=True, help_text='Загрузите скан или электронную версию договора')
    
    # Связь с проектом СМР
    smr = models.ForeignKey(
        СМР,
        on_delete=models.SET_NULL,  # Если СМР удалён, поле станет NULL
        null=True,
        blank=True,
        verbose_name="Проект СМР"
    )
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='lawyers_contracts')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Договор'
        verbose_name_plural = 'Договоры'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.contract_number} - {self.title}"

"""Дополнительные соглашения к договорам"""
class SupplementaryAgreement(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('active', 'Действующее'),
        ('expired', 'Истекло'),
        ('terminated', 'Расторгнуто'),
    ]
    
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='supplementary_agreements', verbose_name='Договор')
    agreement_number = models.CharField('Номер ДС', max_length=50, help_text='Номер дополнительного соглашения')
    title = models.CharField('Название ДС', max_length=200, help_text='Краткое описание изменений')
    
    # Даты действия ДС
    effective_date = models.DateField('Дата вступления в силу')
    expiration_date = models.DateField('Дата окончания действия', null=True, blank=True, help_text='Оставьте пустым, если ДС действует бессрочно')
    
    # Описание изменений
    changes_description = models.TextField('Описание изменений', help_text='Подробное описание изменений в договоре')
    changes_summary = models.TextField('Краткое резюме изменений', blank=True, help_text='Краткое описание основных изменений')
    
    # Финансовые изменения (если есть)
    amount_change = models.DecimalField('Изменение суммы', max_digits=15, decimal_places=2, null=True, blank=True, help_text='Положительное значение - увеличение, отрицательное - уменьшение')
    new_total_amount = models.DecimalField('Новая общая сумма', max_digits=15, decimal_places=2, null=True, blank=True, help_text='Общая сумма договора после изменений')
    
    # Файл ДС
    agreement_file = models.FileField('Файл ДС', upload_to='contracts/supplementary_agreements/', help_text='Загрузите скан или электронную версию ДС')
    
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Связь с проектом СМР
    smr = models.ForeignKey(
        СМР,
        on_delete=models.SET_NULL,  # Если СМР удалён, поле станет NULL
        null=True,
        blank=True,
        verbose_name="Проект СМР"
    )
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='lawyers_supplementary_agreements')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Дополнительное соглашение'
        verbose_name_plural = 'Дополнительные соглашения'
        ordering = ['-effective_date', '-created_at']
        unique_together = ['contract', 'agreement_number']
    
    def __str__(self):
        return f"ДС №{self.agreement_number} к {self.contract.contract_number}"
    
    def get_amount_change_display(self):
        """Возвращает отображаемое значение изменения суммы"""
        if self.amount_change is None:
            return '-'
        elif self.amount_change > 0:
            return f"+{self.amount_change}"
        else:
            return str(self.amount_change)

"""Документы договоров"""
class ContractDocument(models.Model):
    DOCUMENT_TYPES = [
        ('contract', 'Договор'),
        ('annex', 'Приложение'),
        ('specification', 'Спецификация'),
        ('protocol', 'Протокол'),
        ('act', 'Акт'),
        ('other', 'Прочие'),
    ]
    
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='documents', verbose_name='Договор')
    document_type = models.CharField('Тип документа', max_length=20, choices=DOCUMENT_TYPES)
    title = models.CharField('Название документа', max_length=200)
    file = models.FileField('Файл', upload_to='contracts/documents/')
    version = models.CharField('Версия', max_length=20, default='1.0')
    upload_date = models.DateTimeField('Дата загрузки', auto_now_add=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Загрузил', related_name='lawyers_contract_documents')
    
    # Связь с проектом СМР
    smr = models.ForeignKey(
        СМР,
        on_delete=models.SET_NULL,  # Если СМР удалён, поле станет NULL
        null=True,
        blank=True,
        verbose_name="Проект СМР"
    )
    
    class Meta:
        verbose_name = 'Документ договора'
        verbose_name_plural = 'Документы договоров'
        ordering = ['-upload_date']
    
    def __str__(self):
        return f"{self.contract.contract_number} - {self.title}"

"""Переписка"""
class Correspondence(models.Model):
    CORRESPONDENCE_TYPES = [
        ('email', 'Email'),
        ('letter', 'Письмо'),
        ('fax', 'Факс'),
        ('courier', 'Курьер'),
        ('other', 'Прочие'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Низкий'),
        ('medium', 'Средний'),
        ('high', 'Высокий'),
        ('urgent', 'Срочный'),
    ]
    
    subject = models.CharField('Тема', max_length=200)
    correspondence_type = models.CharField('Тип переписки', max_length=20, choices=CORRESPONDENCE_TYPES)
    counterparty = models.CharField('Контрагент', max_length=200)
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, null=True, blank=True, verbose_name='Связанный договор')
    
    direction = models.CharField('Направление', max_length=10, choices=[
        ('incoming', 'Входящая'),
        ('outgoing', 'Исходящая'),
    ])
    
    date_received = models.DateTimeField('Дата получения/отправки')
    priority = models.CharField('Приоритет', max_length=20, choices=PRIORITY_CHOICES, default='medium')
    
    content = models.TextField('Содержание')
    attachments = models.FileField('Вложения', upload_to='correspondence/attachments/', blank=True)
    
    status = models.CharField('Статус', max_length=20, choices=[
        ('new', 'Новое'),
        ('in_progress', 'В работе'),
        ('completed', 'Завершено'),
        ('archived', 'Архивировано'),
    ], default='new')
    
    # Связь с проектом СМР
    smr = models.ForeignKey(
        СМР,
        on_delete=models.SET_NULL,  # Если СМР удалён, поле станет NULL
        null=True,
        blank=True,
        verbose_name="Проект СМР"
    )
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='lawyers_correspondence')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Переписка'
        verbose_name_plural = 'Переписка'
        ordering = ['-date_received']
    
    def __str__(self):
        return f"{self.subject} - {self.counterparty}"

"""Претензии"""
class Claim(models.Model):
    CLAIM_TYPES = [
        ('quality', 'Качество'),
        ('delivery', 'Поставка'),
        ('payment', 'Оплата'),
        ('contract', 'Договорные обязательства'),
        ('other', 'Прочие'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('sent', 'Отправлена'),
        ('received', 'Получена'),
        ('in_progress', 'В рассмотрении'),
        ('resolved', 'Разрешена'),
        ('rejected', 'Отклонена'),
        ('closed', 'Закрыта'),
    ]
    
    title = models.CharField('Название претензии', max_length=200)
    claim_type = models.CharField('Тип претензии', max_length=20, choices=CLAIM_TYPES)
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, null=True, blank=True, verbose_name='Связанный договор')
    counterparty = models.CharField('Контрагент', max_length=200)
    
    claim_date = models.DateField('Дата претензии')
    due_date = models.DateField('Срок ответа', null=True, blank=True)
    amount = models.DecimalField('Сумма претензии', max_digits=15, decimal_places=2, null=True, blank=True)
    currency = models.CharField('Валюта', max_length=10, default='RUB', help_text='Введите код валюты (например: RUB, USD, EUR)')
    tax_rate = models.DecimalField('Налоговая ставка (%)', max_digits=5, decimal_places=2, null=True, blank=True, help_text='Процентная ставка НДС или другого налога')
    
    description = models.TextField('Описание претензии')
    requirements = models.TextField('Требования', blank=True)
    evidence = models.TextField('Обоснование', blank=True)
    
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='draft')
    response = models.TextField('Ответ на претензию', blank=True)
    response_date = models.DateField('Дата ответа', null=True, blank=True)
    
    # Связь с проектом СМР
    smr = models.ForeignKey(
        СМР,
        on_delete=models.SET_NULL,  # Если СМР удалён, поле станет NULL
        null=True,
        blank=True,
        verbose_name="Проект СМР"
    )
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='lawyers_claims')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Претензия'
        verbose_name_plural = 'Претензии'
        ordering = ['-claim_date']
    
    def __str__(self):
        return f"{self.title} - {self.counterparty}"

"""Юридические документы"""
class LegalDocument(models.Model):
    DOCUMENT_CATEGORIES = [
        ('contract_template', 'Шаблон договора'),
        ('claim_template', 'Шаблон претензии'),
        ('legal_opinion', 'Правовое заключение'),
        ('regulation', 'Положение'),
        ('instruction', 'Инструкция'),
        ('form', 'Форма документа'),
        ('other', 'Прочие'),
    ]
    
    title = models.CharField('Название документа', max_length=200)
    category = models.CharField('Категория', max_length=20, choices=DOCUMENT_CATEGORIES)
    description = models.TextField('Описание', blank=True)
    
    file = models.FileField('Файл', upload_to='legal_documents/')
    version = models.CharField('Версия', max_length=20, default='1.0')
    
    is_active = models.BooleanField('Активный', default=True)
    is_template = models.BooleanField('Шаблон', default=False)
    
    tags = models.CharField('Теги', max_length=500, blank=True, help_text='Разделяйте теги запятыми')
    
    # Связь с проектом СМР
    smr = models.ForeignKey(
        СМР,
        on_delete=models.SET_NULL,  # Если СМР удалён, поле станет NULL
        null=True,
        blank=True,
        verbose_name="Проект СМР"
    )
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='lawyers_legal_documents')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Юридический документ'
        verbose_name_plural = 'Юридические документы'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title

"""Юридические дела"""
class LegalCase(models.Model):
    CASE_TYPES = [
        ('litigation', 'Судебное разбирательство'),
        ('arbitration', 'Арбитраж'),
        ('mediation', 'Медиация'),
        ('negotiation', 'Переговоры'),
        ('other', 'Прочие'),
    ]
    
    STATUS_CHOICES = [
        ('open', 'Открыто'),
        ('in_progress', 'В процессе'),
        ('pending', 'Приостановлено'),
        ('resolved', 'Разрешено'),
        ('closed', 'Закрыто'),
    ]
    
    title = models.CharField('Название дела', max_length=200)
    case_type = models.CharField('Тип дела', max_length=20, choices=CASE_TYPES)
    case_number = models.CharField('Номер дела', max_length=50, blank=True)
    
    counterparty = models.CharField('Контрагент', max_length=200)
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, null=True, blank=True, verbose_name='Связанный договор')
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, null=True, blank=True, verbose_name='Связанная претензия')
    
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания', null=True, blank=True)
    
    description = models.TextField('Описание дела')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='open')
    
    court = models.CharField('Суд/Инстанция', max_length=200, blank=True)
    judge = models.CharField('Судья', max_length=200, blank=True)
    
    result = models.TextField('Результат', blank=True)
    notes = models.TextField('Примечания', blank=True)
    
    # Связь с проектом СМР
    smr = models.ForeignKey(
        СМР,
        on_delete=models.SET_NULL,  # Если СМР удалён, поле станет NULL
        null=True,
        blank=True,
        verbose_name="Проект СМР"
    )
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='lawyers_legal_cases')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Юридическое дело'
        verbose_name_plural = 'Юридические дела'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.case_number} - {self.title}"
