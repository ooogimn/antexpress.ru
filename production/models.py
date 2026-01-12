from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from participants.models import Organization
from supply.models import TMC, Warehouse

"""Модель Строительно-Монтажных Работ (СМР)"""
class СМР(models.Model):
    STATUS_CHOICES = [
        ('planning', 'Планирование'),
        ('in_progress', 'В работе'),
        ('completed', 'Завершен'),
        ('suspended', 'Приостановлен'),
    ]
    
    name = models.CharField('Название СМР', max_length=200)
    description = models.TextField('Описание', blank=True)
    address = models.TextField('Адрес объекта')
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания', null=True, blank=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='planning')
    manager = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, verbose_name='Прораб')
    
    # Поля для плана, факта и разницы
    planned_cost = models.DecimalField('Плановая стоимость', max_digits=15, decimal_places=2, null=True, blank=True, help_text='Плановая стоимость работ')
    actual_cost = models.DecimalField('Фактическая стоимость', max_digits=15, decimal_places=2, null=True, blank=True, help_text='Фактическая стоимость работ')
    cost_difference = models.DecimalField('Разница в стоимости', max_digits=15, decimal_places=2, null=True, blank=True, help_text='Разница между планом и фактом')
    
    planned_duration = models.IntegerField('Плановая продолжительность (дни)', null=True, blank=True, help_text='Плановая продолжительность работ в днях')
    actual_duration = models.IntegerField('Фактическая продолжительность (дни)', null=True, blank=True, help_text='Фактическая продолжительность работ в днях')
    duration_difference = models.IntegerField('Разница в продолжительности (дни)', null=True, blank=True, help_text='Разница между плановой и фактической продолжительностью')
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Создал', related_name='created_smr')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True, null=True, blank=True,)
    
    class Meta:
        verbose_name = 'СМР'
        verbose_name_plural = 'СМР'
        ordering = ['-start_date']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Автоматический расчет разницы в стоимости
        if self.planned_cost is not None and self.actual_cost is not None:
            self.cost_difference = self.actual_cost - self.planned_cost
        
        # Автоматический расчет разницы в продолжительности
        if self.planned_duration is not None and self.actual_duration is not None:
            self.duration_difference = self.actual_duration - self.planned_duration
        
        super().save(*args, **kwargs)
    
    def get_total_cost(self, pricing_type='cost_price'):
        """Получить общую стоимость проекта СМР по типу расценки"""
        total = Decimal('0.00')
        for section in self.sections.all():
            total += section.get_total_cost(pricing_type)
        return total

    def get_all_costs(self):
        """Получить словарь со всеми типами стоимостей проекта"""
        return {
            'cost_price': self.get_total_cost('cost_price'),
            'actual_price': self.get_total_cost('actual_price'),
            'calculated_price': self.get_total_cost('calculated_price'),
            'client_price': self.get_total_cost('client_price'),
        }

"""Модель раздела проекта"""
class Section(models.Model):
    project = models.ForeignKey(СМР, on_delete=models.CASCADE, verbose_name='СМР', related_name='sections')
    name = models.CharField('Название раздела', max_length=200)
    description = models.TextField('Описание', blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True, null=True, blank=True,)
    
    class Meta:
        verbose_name = 'Раздел'
        verbose_name_plural = 'Разделы'
        ordering = ['project', 'order', 'name']
    
    def __str__(self):
        return f"{self.project.name} - {self.name}"
    
    def get_total_cost(self, pricing_type='cost_price'):
        """Получить общую стоимость раздела по типу расценки"""
        total = Decimal('0.00')
        # Стоимость подразделов
        for subsection in self.subsections.all():
            total += subsection.get_total_cost(pricing_type)
        # Стоимость видов работ, напрямую привязанных к разделу
        for work_type in self.work_types.all():
            total += work_type.get_total_cost(pricing_type)
        return total

    def get_all_costs(self):
        """Получить словарь со всеми типами стоимостей раздела"""
        return {
            'cost_price': self.get_total_cost('cost_price'),
            'actual_price': self.get_total_cost('actual_price'),
            'calculated_price': self.get_total_cost('calculated_price'),
            'client_price': self.get_total_cost('client_price'),
        }

"""Модель подраздела"""
class Subsection(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, verbose_name='Раздел', related_name='subsections')
    name = models.CharField('Название подраздела', max_length=200)
    description = models.TextField('Описание', blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Подраздел'
        verbose_name_plural = 'Подразделы'
        ordering = ['section', 'order', 'name']
    
    def __str__(self):
        return f"{self.section.name} - {self.name}"
    
    def get_total_cost(self, pricing_type='cost_price'):
        """Получить общую стоимость подраздела по типу расценки"""
        total = Decimal('0.00')
        for work_type in self.work_types.all():
            total += work_type.get_total_cost(pricing_type)
        return total

    def get_all_costs(self):
        """Получить словарь со всеми типами стоимостей подраздела"""
        return {
            'cost_price': self.get_total_cost('cost_price'),
            'actual_price': self.get_total_cost('actual_price'),
            'calculated_price': self.get_total_cost('calculated_price'),
            'client_price': self.get_total_cost('client_price'),
        }

"""Модель вида работ"""
class WorkType(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, verbose_name='Раздел', related_name='work_types', null=True, blank=True)
    subsection = models.ForeignKey(Subsection, on_delete=models.CASCADE, verbose_name='Подраздел', related_name='work_types', null=True, blank=True)
    name = models.CharField('Название вида работ', max_length=200)
    description = models.TextField('Описание', blank=True)
    unit = models.CharField('Единица измерения', max_length=50, default='шт')
    order = models.PositiveIntegerField('Порядок', default=0)
    
    # Новые поля для привязки к осям и отметкам
    axis_from = models.CharField('В осях от', max_length=10, blank=True, help_text='Например: А-1')
    axis_to = models.CharField('В осях до', max_length=10, blank=True, help_text='Например: Б-5')
    elevation = models.DecimalField('На отметке', max_digits=8, decimal_places=3, null=True, blank=True, 
                                   help_text='Например: +2.500 или -1.200')
    
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Вид работ'
        verbose_name_plural = 'Виды работ'
        ordering = ['order', 'name']
        constraints = [
            models.CheckConstraint(
                check=models.Q(section__isnull=False) | models.Q(subsection__isnull=False),
                name='work_type_must_have_section_or_subsection'
            )
        ]
    
    def __str__(self):
        parent = self.subsection if self.subsection else self.section
        return f"{parent.name} - {self.name}"
    
    @property
    def axis_info(self):
        """Получить информацию об осях в удобном формате"""
        if self.axis_from and self.axis_to:
            return f"{self.axis_from} - {self.axis_to}"
        elif self.axis_from:
            return self.axis_from
        elif self.axis_to:
            return self.axis_to
        return "Не указано"
    
    @property
    def elevation_display(self):
        """Получить отметку в удобном формате"""
        if self.elevation is not None:
            if self.elevation >= 0:
                return f"+{self.elevation}"
            else:
                return str(self.elevation)
        return "Не указано"
    
    def get_project(self):
        """Получить проект, к которому относится вид работ"""
        if self.subsection:
            return self.subsection.section.project
        elif self.section:
            return self.section.project
        return None
    
    def get_total_cost(self, pricing_type='cost_price'):
        """Получить общую стоимость вида работ по типу расценки"""
        total = Decimal('0.00')
        # Стоимость подвидов работ
        for subwork_type in self.subwork_types.all():
            total += subwork_type.get_total_cost(pricing_type)
        # Стоимость работ, напрямую привязанных к виду работ
        for work in self.works.all():
            total += work.get_total_cost(pricing_type)
        # Стоимость материалов, напрямую привязанных к виду работ
        for material in self.materials.all():
            total += material.get_total_cost(pricing_type)
        return total

    def get_all_costs(self):
        """Получить словарь со всеми типами стоимостей вида работ"""
        return {
            'cost_price': self.get_total_cost('cost_price'),
            'actual_price': self.get_total_cost('actual_price'),
            'calculated_price': self.get_total_cost('calculated_price'),
            'client_price': self.get_total_cost('client_price'),
        }

"""Модель подвида работ"""
class WorkSubtype(models.Model):
    work_type = models.ForeignKey(WorkType, on_delete=models.CASCADE, verbose_name='Вид работ', related_name='subwork_types')
    name = models.CharField('Название подвида работ', max_length=200)
    description = models.TextField('Описание', blank=True)
    unit = models.CharField('Единица измерения', max_length=50, default='шт')
    order = models.PositiveIntegerField('Порядок', default=0)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Подвид работ'
        verbose_name_plural = 'Подвиды работ'
        ordering = ['work_type', 'order', 'name']
    
    def __str__(self):
        return f"{self.work_type.name} - {self.name}"
    
    def get_total_cost(self, pricing_type='cost_price'):
        """Получить общую стоимость подвида работ по типу расценки"""
        total = Decimal('0.00')
        # Стоимость работ подвида
        for work in self.works.all():
            total += work.get_total_cost(pricing_type)
        # Стоимость материалов подвида
        for material in self.materials.all():
            total += material.get_total_cost(pricing_type)
        return total

    def get_all_costs(self):
        """Получить словарь со всеми типами стоимостей подвида работ"""
        return {
            'cost_price': self.get_total_cost('cost_price'),
            'actual_price': self.get_total_cost('actual_price'),
            'calculated_price': self.get_total_cost('calculated_price'),
            'client_price': self.get_total_cost('client_price'),
        }
    
    def get_project(self):
        """Получить проект, к которому относится подвид работ"""
        return self.work_type.get_project()

"""Модель работы (СМР)"""
class Work(models.Model):
    work_type = models.ForeignKey(WorkType, on_delete=models.CASCADE, verbose_name='Вид работ', related_name='works', null=True, blank=True)
    work_subtype = models.ForeignKey(WorkSubtype, on_delete=models.CASCADE, verbose_name='Подвид работ', related_name='works', null=True, blank=True)
    name = models.CharField('Название работы', max_length=200)
    description = models.TextField('Описание', blank=True)
    
    # Количество и единицы измерения
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=3, validators=[MinValueValidator(Decimal('0.001'))])
    unit = models.CharField('Единица измерения', max_length=50, default='шт')
    
    # Расценки с НДС
    cost_price_with_vat = models.DecimalField('Себестоимость с НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    actual_price_with_vat = models.DecimalField('Факт с НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    calculated_price_with_vat = models.DecimalField('Расчётная с НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    client_price_with_vat = models.DecimalField('Клиентская с НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    
    # Расценки без НДС
    cost_price_without_vat = models.DecimalField('Себестоимость без НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    actual_price_without_vat = models.DecimalField('Факт без НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    calculated_price_without_vat = models.DecimalField('Расчётная без НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    client_price_without_vat = models.DecimalField('Клиентская без НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Работа'
        verbose_name_plural = 'Работы'
        constraints = [
            models.CheckConstraint(
                check=models.Q(work_type__isnull=False) | models.Q(work_subtype__isnull=False),
                name='work_must_have_type_or_subtype'
            )
        ]
    
    def __str__(self):
        return self.name
    
    def get_total_cost(self, pricing_type='cost_price'):
        """Получить общую стоимость работы по типу расценки (с НДС)"""
        price_field_map = {
            'cost_price': self.cost_price_with_vat,
            'actual_price': self.actual_price_with_vat,
            'calculated_price': self.calculated_price_with_vat,
            'client_price': self.client_price_with_vat,
        }
        unit_price = price_field_map.get(pricing_type, Decimal('0.00'))
        return unit_price * self.quantity
    
    @property
    def total_cost_price(self):
        """Общая себестоимость работы"""
        return self.get_total_cost('cost_price')
    
    @property
    def total_actual_price(self):
        """Общая фактическая стоимость работы"""
        return self.get_total_cost('actual_price')
    
    @property
    def total_calculated_price(self):
        """Общая расчётная стоимость работы"""
        return self.get_total_cost('calculated_price')
    
    @property
    def total_client_price(self):
        """Общая клиентская стоимость работы"""
        return self.get_total_cost('client_price')
    
    def get_project(self):
        """Получить проект, к которому относится работа"""
        if self.work_subtype:
            return self.work_subtype.get_project()
        elif self.work_type:
            return self.work_type.get_project()
        return None

"""Модель материала для работ"""
class WorkMaterial(models.Model):
    work_type = models.ForeignKey(WorkType, on_delete=models.CASCADE, verbose_name='Вид работ', related_name='materials', null=True, blank=True)
    work_subtype = models.ForeignKey(WorkSubtype, on_delete=models.CASCADE, verbose_name='Подвид работ', related_name='materials', null=True, blank=True)
    name = models.CharField('Название материала', max_length=200)
    description = models.TextField('Описание', blank=True)
    
    # Количество и единицы измерения
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=3, validators=[MinValueValidator(Decimal('0.001'))])
    unit = models.CharField('Единица измерения', max_length=50, default='шт')
    
    # Цены с НДС
    cost_price_with_vat = models.DecimalField('Себестоимость с НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    actual_price_with_vat = models.DecimalField('Факт с НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    calculated_price_with_vat = models.DecimalField('Расчётная с НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    client_price_with_vat = models.DecimalField('Клиентская с НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    
    # Цены без НДС
    cost_price_without_vat = models.DecimalField('Себестоимость без НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    actual_price_without_vat = models.DecimalField('Факт без НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    calculated_price_without_vat = models.DecimalField('Расчётная без НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    client_price_without_vat = models.DecimalField('Клиентская без НДС', max_digits=15, decimal_places=2, default=Decimal('0.00'))
    
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Материал для работ'
        verbose_name_plural = 'Материалы для работ'
        constraints = [
            models.CheckConstraint(
                check=models.Q(work_type__isnull=False) | models.Q(work_subtype__isnull=False),
                name='material_must_have_type_or_subtype'
            )
        ]
    
    def __str__(self):
        return self.name
    
    def get_total_cost(self, pricing_type='cost_price'):
        """Получить общую стоимость материала по типу расценки (с НДС)"""
        price_field_map = {
            'cost_price': self.cost_price_with_vat,
            'actual_price': self.actual_price_with_vat,
            'calculated_price': self.calculated_price_with_vat,
            'client_price': self.client_price_with_vat,
        }
        unit_price = price_field_map.get(pricing_type, Decimal('0.00'))
        return unit_price * self.quantity
    
    @property
    def total_cost_price(self):
        """Общая себестоимость материала"""
        return self.get_total_cost('cost_price')
    
    @property
    def total_actual_price(self):
        """Общая фактическая стоимость материала"""
        return self.get_total_cost('actual_price')
    
    @property
    def total_calculated_price(self):
        """Общая расчётная стоимость материала"""
        return self.get_total_cost('calculated_price')
    
    @property
    def total_client_price(self):
        """Общая клиентская стоимость материала"""
        return self.get_total_cost('client_price')

"""Модель наряда на работу"""
class WorkOrder(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('in_progress', 'В работе'),
        ('completed', 'Завершен'),
        ('cancelled', 'Отменен'),
    ]
    
    work_type = models.ForeignKey(WorkType, on_delete=models.CASCADE, verbose_name='Вид работ', null=True, blank=True)
    work_subtype = models.ForeignKey(WorkSubtype, on_delete=models.CASCADE, verbose_name='Подвид работ', null=True, blank=True)
    contractor = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Контрагент')
    title = models.CharField('Название работы', max_length=200)
    description = models.TextField('Описание работ')
    planned_start = models.DateField('Планируемая дата начала')
    planned_end = models.DateField('Планируемая дата окончания')
    actual_start = models.DateField('Фактическая дата начала', null=True, blank=True)
    actual_end = models.DateField('Фактическая дата окончания', null=True, blank=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='new')
    progress = models.IntegerField('Прогресс (%)', default=0, validators=[MinValueValidator(0)])
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', null=True, blank=True,)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True, null=True, blank=True,)
    
    class Meta:
        verbose_name = 'Наряд на работу'
        verbose_name_plural = 'Наряды на работы'
        ordering = ['-created_at']
        constraints = [
            models.CheckConstraint(
                check=models.Q(work_type__isnull=False) | models.Q(work_subtype__isnull=False),
                name='work_order_must_have_type_or_subtype'
            )
        ]
    
    def __str__(self):
        return f"{self.title} - {self.contractor.name}"
    
    @property
    def project(self):
        """Получить СМР через вид работ или подвид работ"""
        if self.work_subtype:
            return self.work_subtype.get_project()
        elif self.work_type:
            return self.work_type.get_project()
        return None

"""Модель заявки на материалы"""
class MaterialRequest(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('approved', 'Одобрена'),
        ('in_progress', 'В обработке'),
        ('completed', 'Выполнена'),
        ('cancelled', 'Отменена'),
    ]
    
    title = models.CharField('Название заявки', max_length=200, default='Заявка на материалы')
    description = models.TextField('Описание', blank=True)
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, verbose_name='Наряд на работу')
    material = models.ForeignKey(TMC, on_delete=models.CASCADE, verbose_name='Материал')
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=2, 
                                  validators=[MinValueValidator(Decimal('0.01'))])
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, verbose_name='Склад')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='new')
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Запросил')
    requested_at = models.DateTimeField('Дата запроса', auto_now_add=True)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, 
                                   verbose_name='Одобрил', related_name='approved_requests')
    approved_at = models.DateTimeField('Дата одобрения', null=True, blank=True)
    notes = models.TextField('Примечания', blank=True)
    
    # Связь с заявкой на поставку
    supply_request = models.ForeignKey('supply.SupplyRequest', on_delete=models.SET_NULL, null=True, blank=True, 
                                      verbose_name='Заявка на поставку', related_name='material_requests')
    
    class Meta:
        verbose_name = 'Заявка на материалы'
        verbose_name_plural = 'Заявки на материалы'
        ordering = ['-requested_at']
    
    def __str__(self):
        return f"{self.material.name} - {self.quantity} {self.material.unit}"
    
    def create_supply_request(self):
        """Создает заявку на поставку для данной заявки на материалы"""
        if not self.supply_request:
            try:
                # Импортируем здесь для избежания циклического импорта
                from supply.models import SupplyRequest
                supply_request = SupplyRequest.create_from_material_request(self)
                self.supply_request = supply_request
                self.save(update_fields=['supply_request'])
                return supply_request
            except Exception as e:
                # Логируем ошибку, но не прерываем выполнение
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Ошибка создания заявки на поставку: {e}")
                return None
        return self.supply_request

"""Модель расхода материалов"""
class MaterialConsumption(models.Model):
    work_type = models.ForeignKey(WorkType, on_delete=models.CASCADE, verbose_name='Вид работ', null=True, blank=True)
    material = models.ForeignKey(TMC, on_delete=models.CASCADE, verbose_name='Материал')
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=2, 
                                  validators=[MinValueValidator(Decimal('0.01'))])
    consumed_at = models.DateTimeField('Дата расхода', auto_now_add=True)
    consumed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Расходовал')
    notes = models.TextField('Примечания', blank=True)
    
    class Meta:
        verbose_name = 'Расход материала'
        verbose_name_plural = 'Расходы материалов'
        ordering = ['-consumed_at']
    
    def __str__(self):
        return f"{self.material.name} - {self.quantity} {self.material.unit}"
    
    @property
    def project(self):
        """Получить СМР через вид работ и раздел"""
        if self.work_type and self.work_type.section:
            return self.work_type.section.project
        return None

"""Модель прогресса выполнения работ"""
class WorkProgress(models.Model):
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, verbose_name='Наряд на работу')
    progress_percent = models.IntegerField('Процент выполнения', validators=[MinValueValidator(0)])
    description = models.TextField('Описание выполненной работы')
    photos = models.ImageField('Фотографии', upload_to='work_progress/', blank=True)
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Отчитался')
    reported_at = models.DateTimeField('Дата отчета', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Прогресс работ'
        verbose_name_plural = 'Прогресс работ'
        ordering = ['-reported_at']
    
    def __str__(self):
        return f"{self.work_order.title} - {self.progress_percent}%"

"""Модель медиафайлов проекта СМР"""
class ProjectMedia(models.Model):
    MEDIA_TYPES = [
        ('photo', 'Фото'),
        ('video', 'Видео'),
    ]
    
    project = models.ForeignKey(СМР, on_delete=models.CASCADE, verbose_name='Проект СМР', related_name='media_files')
    media_type = models.CharField('Тип медиа', max_length=10, choices=MEDIA_TYPES)
    file = models.FileField('Файл', upload_to='projects/%Y/%m/%d/')
    title = models.CharField('Название', max_length=200, blank=True)
    description = models.TextField('Описание', blank=True)
    is_featured = models.BooleanField('Главное изображение', default=False, help_text='Отображается как основное изображение проекта')
    order = models.PositiveIntegerField('Порядок', default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Загрузил')
    created_at = models.DateTimeField('Дата загрузки', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Медиафайл проекта'
        verbose_name_plural = 'Медиафайлы проектов'
        ordering = ['project', 'order', '-created_at']
        unique_together = ['project', 'is_featured']
    
    def __str__(self):
        return f"{self.project.name} - {self.get_media_type_display()}"
    
    def get_file_url(self):
        """Получить URL файла"""
        return self.file.url if self.file else None
    
    def get_file_type(self):
        """Определить тип файла по расширению"""
        if self.file:
            ext = self.file.name.split('.')[-1].lower()
            if ext in ['jpg', 'jpeg', 'png', 'gif', 'webp']:
                return 'image'
            elif ext in ['mp4', 'avi', 'mov', 'wmv', 'webm']:
                return 'video'
        return 'unknown'
    
    def save(self, *args, **kwargs):
        # Если это главное изображение, снимаем флаг с других файлов этого проекта
        if self.is_featured and self.media_type == 'photo':
            ProjectMedia.objects.filter(
                project=self.project, 
                is_featured=True, 
                media_type='photo'
            ).exclude(pk=self.pk).update(is_featured=False)
        super().save(*args, **kwargs)


"""Модель прогресса реализации проектов СМР"""
class ProjectProgress(models.Model):
    """Прогресс реализации проектов СМР"""
    smr_project = models.OneToOneField(СМР, on_delete=models.CASCADE, related_name='progress', verbose_name="Проект СМР")
    
    completion_percentage = models.PositiveIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        default=0,
        verbose_name="Процент выполнения"
    )
    
    current_stage = models.CharField(max_length=200, verbose_name="Текущий этап")
    description = models.TextField(verbose_name="Описание прогресса")
    
    # Фотографии прогресса
    progress_images = models.ManyToManyField('blog.PostImage', blank=True, verbose_name="Фотографии прогресса")
    
    # Видео прогресса
    progress_video_url = models.URLField(blank=True, verbose_name="URL видео прогресса")
    
    last_updated = models.DateTimeField(auto_now=True, verbose_name="Последнее обновление")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    class Meta:
        verbose_name = "Прогресс проекта"
        verbose_name_plural = "Прогресс проектов"
        ordering = ['-last_updated']
    
    def __str__(self):
        return f"Прогресс {self.smr_project}: {self.completion_percentage}%"
    
    def get_progress_status(self):
        """Получить статус прогресса"""
        if self.completion_percentage == 0:
            return 'Не начат'
        elif self.completion_percentage < 25:
            return 'Начальная стадия'
        elif self.completion_percentage < 50:
            return 'В процессе'
        elif self.completion_percentage < 75:
            return 'Почти завершен'
        elif self.completion_percentage < 100:
            return 'Завершается'
        else:
            return 'Завершен'
    
    def get_progress_color(self):
        """Получить цвет для отображения прогресса"""
        if self.completion_percentage == 0:
            return 'secondary'
        elif self.completion_percentage < 25:
            return 'warning'
        elif self.completion_percentage < 50:
            return 'info'
        elif self.completion_percentage < 75:
            return 'primary'
        elif self.completion_percentage < 100:
            return 'success'
        else:
            return 'success'
