from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
from participants.models import Employee, Organization
from supply.core.models import TMC
from production.models import СМР, WorkOrder

"""Модель заявки на поставку"""
class SupplyRequest(models.Model):
    PRIORITY_CHOICES = [
        ('low', 'Низкий'),
        ('medium', 'Средний'),
        ('high', 'Высокий'),
        ('urgent', 'Срочный'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('submitted', 'Подана'),
        ('approved', 'Утверждена'),
        ('in_progress', 'В работе'),
        ('delivery', 'Доставляется'),
        ('completed', 'Выполнена'),
        ('cancelled', 'Отменена'),
    ]
    
    number = models.CharField('Номер заявки', max_length=50, unique=True)
    title = models.CharField('Название заявки', max_length=200)
    description = models.TextField('Описание', blank=True)
    
    # Привязка к проекту СМР
    smr = models.ForeignKey(СМР, on_delete=models.CASCADE, verbose_name='Проект СМР', null=True, blank=True,
                           related_name='supply_requests')
    
    # Связь с нарядом на работу (из MaterialRequest)
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, verbose_name='Наряд на работу', 
                                  null=True, blank=True, related_name='supply_requests')
    
    # Приоритет и статус
    priority = models.CharField('Приоритет', max_length=20, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Сроки
    requested_date = models.DateField('Дата заявки', default=timezone.now)
    required_date = models.DateField('Требуемая дата поставки')
    
    # Участники
    requester = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name='Заявитель', null=True, blank=True)
    contractor = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Поставщик', 
                                  null=True, blank=True)
    
    # Утверждение
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, 
                                   verbose_name='Утвердил', related_name='supply_requests_approved')
    approved_at = models.DateTimeField('Дата утверждения', null=True, blank=True)
    
    # Взятие в работу
    started_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                  verbose_name='В работу взял', related_name='supply_requests_started')
    started_at = models.DateTimeField('Дата взятия в работу', null=True, blank=True)
    
    # Дополнительная информация
    notes = models.TextField('Примечания', blank=True)
    total_amount = models.DecimalField('Общая сумма', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    
    # Системные поля
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', 
                                  related_name='supply_requests_created')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        verbose_name = 'Заявка на поставку'
        verbose_name_plural = 'Заявки на поставку'
        ordering = ['-requested_date', '-created_at']

    def __str__(self):
        return f"{self.number} - {self.title}"

    def save(self, *args, **kwargs):
        # Автоматический расчет общей суммы только для существующих объектов
        super().save(*args, **kwargs)
        if self.pk:
            self.update_total_amount()

    def update_total_amount(self):
        """Обновляет общую сумму заявки"""
        total = sum(item.total_amount for item in self.items.all())
        self.total_amount = total
        SupplyRequest.objects.filter(pk=self.pk).update(total_amount=total)

    def get_categories(self):
        """Возвращает категории ТМЦ в заявке"""
        return set(item.tmc.subcategory.category for item in self.items.all())

    def get_categories_display(self):
        """Возвращает строку с названиями категорий"""
        categories = self.get_categories()
        return ', '.join(cat.name for cat in categories)
    
    def can_edit(self, user):
        """Проверяет, может ли пользователь редактировать заявку"""
        if self.status == 'in_progress':
            return self.started_by == user
        elif self.status in ['draft', 'submitted']:
            return self.created_by == user
        return False
    
    def is_fully_documented(self):
        """Проверяет, все ли позиции имеют необходимые документы"""
        for item in self.items.all():
            if not item.is_fully_documented():
                return False
        return True
    
    def check_completion_status(self):
        """Проверяет и обновляет статус заявки на основе документов"""
        if self.status == 'in_progress' and self.is_fully_documented():
            self.status = 'delivery'
            self.save()
            return True
        return False

    @classmethod
    def create_from_material_request(cls, material_request):
        """Создает заявку на поставку из заявки на материалы"""
        from django.utils import timezone
        from datetime import timedelta
        
        # Генерируем уникальный номер заявки
        number = f"SR-{timezone.now().strftime('%Y%m%d')}-{cls.objects.count() + 1:04d}"
        
        # Определяем требуемую дату (по умолчанию через 7 дней)
        required_date = timezone.now().date() + timedelta(days=7)
        
        # Получаем проект СМР через наряд на работу
        smr = material_request.work_order.project if material_request.work_order else None
        
        # Создаем заявку на поставку
        supply_request = cls.objects.create(
            number=number,
            title=f"Заявка на поставку: {material_request.title}",
            description=material_request.description or f"Автоматически создана из заявки на материалы: {material_request.material.name}",
            smr=smr,
            work_order=material_request.work_order,
            priority='medium',
            status='draft',
            requested_date=timezone.now().date(),
            required_date=required_date,
            requester=None,  # Будет заполнено позже
            created_by=material_request.requested_by,
            notes=f"Автоматически создана из заявки на материалы ID: {material_request.id}"
        )
        
        # Создаем позицию заявки
        SupplyRequestItem.objects.create(
            request=supply_request,
            tmc=material_request.material,
            quantity=material_request.quantity,
            estimated_price=Decimal('0.00'),  # Будет заполнено позже
            notes=f"Из заявки на материалы: {material_request.notes or ''}"
        )
        
        return supply_request

"""Модель позиции заявки на поставку"""
class SupplyRequestItem(models.Model):
    request = models.ForeignKey(SupplyRequest, on_delete=models.CASCADE, verbose_name='Заявка', related_name='items')
    tmc = models.ForeignKey(TMC, on_delete=models.CASCADE, verbose_name='ТМЦ')
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=2, 
                                 validators=[MinValueValidator(Decimal('0.01'))])
    estimated_price = models.DecimalField('Ориентировочная цена', max_digits=10, decimal_places=2, 
                                        validators=[MinValueValidator(Decimal('0.01'))])
    total_amount = models.DecimalField('Общая сумма', max_digits=15, decimal_places=2, 
                                     validators=[MinValueValidator(Decimal('0.01'))])
    notes = models.TextField('Примечания', blank=True)

    class Meta:
        verbose_name = 'Позиция заявки'
        verbose_name_plural = 'Позиции заявок'
        ordering = ['request', 'tmc']

    def __str__(self):
        return f"{self.request.number} - {self.tmc.name}"

    def save(self, *args, **kwargs):
        # Автоматический расчет общей суммы позиции
        self.total_amount = self.quantity * self.estimated_price
        super().save(*args, **kwargs)
        
        # Обновляем общую сумму заявки после сохранения
        if self.request_id:
            try:
                self.request.update_total_amount()
            except Exception:
                # Игнорируем ошибки при каскадном удалении
                pass

    def delete(self, *args, **kwargs):
        # Сохраняем ссылку на заявку перед удалением
        request = self.request
        super().delete(*args, **kwargs)
        
        # Обновляем общую сумму заявки после удаления
        try:
            request.update_total_amount()
        except Exception:
            # Игнорируем ошибки при каскадном удалении
            pass
    
    def is_fully_documented(self):
        """Проверяет, все ли необходимые документы загружены для позиции"""
        documents = self.documents.all()
        has_commercial_offer = documents.filter(document_type='commercial_offer').exists()
        has_invoice = documents.filter(document_type='invoice').exists()
        has_payment_order = documents.filter(document_type='payment_order').exists()
        
        return has_commercial_offer and has_invoice and has_payment_order
    
    def get_documents_status(self):
        """Возвращает статус документов позиции"""
        documents = self.documents.all()
        status = {
            'commercial_offer': documents.filter(document_type='commercial_offer').count(),
            'invoice': documents.filter(document_type='invoice').count(),
            'payment_order': documents.filter(document_type='payment_order').count(),
        }
        return status

"""Модель утверждения заявки"""
class RequestApproval(models.Model):
    request = models.ForeignKey(SupplyRequest, on_delete=models.CASCADE, verbose_name='Заявка', related_name='approvals')
    approver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Утверждающий')
    approved = models.BooleanField('Утверждено', default=False)
    comments = models.TextField('Комментарии', blank=True)
    approved_at = models.DateTimeField('Дата утверждения', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Утверждение заявки'
        verbose_name_plural = 'Утверждения заявок'
        ordering = ['-approved_at']
        unique_together = ['request', 'approver']
    
    def __str__(self):
        status = "Утверждено" if self.approved else "Отклонено"
        return f"{self.request.number} - {self.approver.username} ({status})"

"""Модель документа позиции заявки"""
class RequestItemDocument(models.Model):
    DOCUMENT_TYPE_CHOICES = [
        ('commercial_offer', 'Коммерческое предложение'),
        ('invoice', 'Счет на оплату'),
        ('payment_order', 'Платежное поручение'),
    ]
    
    item = models.ForeignKey(SupplyRequestItem, on_delete=models.CASCADE, verbose_name='Позиция заявки', 
                            related_name='documents')
    document_type = models.CharField('Тип документа', max_length=50, choices=DOCUMENT_TYPE_CHOICES)
    title = models.CharField('Название документа', max_length=200)
    file = models.FileField('Файл', upload_to='request_documents/%Y/%m/%d/')
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Загрузил')
    uploaded_at = models.DateTimeField('Дата загрузки', auto_now_add=True)
    notes = models.TextField('Примечания', blank=True)

    class Meta:
        verbose_name = 'Документ позиции заявки'
        verbose_name_plural = 'Документы позиций заявок'
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.get_document_type_display()} - {self.title}"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Проверяем статус завершенности заявки после загрузки документа
        if self.item.request.status == 'in_progress':
            self.item.request.check_completion_status()
    
    def get_file_extension(self):
        """Возвращает расширение файла"""
        return self.file.name.split('.')[-1].lower() if self.file else ''
    
    def get_file_icon(self):
        """Возвращает иконку для файла на основе расширения"""
        ext = self.get_file_extension()
        icon_map = {
            'pdf': 'bi-file-earmark-pdf text-danger',
            'doc': 'bi-file-earmark-word text-primary',
            'docx': 'bi-file-earmark-word text-primary',
            'xls': 'bi-file-earmark-excel text-success',
            'xlsx': 'bi-file-earmark-excel text-success',
            'jpg': 'bi-file-earmark-image text-warning',
            'jpeg': 'bi-file-earmark-image text-warning',
            'png': 'bi-file-earmark-image text-warning',
            'gif': 'bi-file-earmark-image text-warning',
        }
        return icon_map.get(ext, 'bi-file-earmark text-muted')