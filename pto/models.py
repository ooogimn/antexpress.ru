from django.db import models
from django.conf import settings
from production.models import СМР, WorkOrder, Section
from supply.models import TMC


class ProjectP(models.Model):
    """Модель Проект-П (Проектно-технический отдел)"""
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('in_progress', 'В разработке'),
        ('review', 'На рассмотрении'),
        ('approved', 'Утвержден'),
        ('completed', 'Завершен'),
        ('archived', 'Архивирован'),
    ]
    
    name = models.CharField('Название проекта', max_length=200)
    description = models.TextField('Описание проекта', blank=True)
    status = models.CharField('Статус проекта', max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Связи с документациями
    project_documentation = models.ManyToManyField('TechnicalDocument', verbose_name='Проектная документация', 
                                                  related_name='project_p_docs', blank=True)
    working_documentation = models.ManyToManyField('TechnicalDocument', verbose_name='Рабочая документация', 
                                                  related_name='project_p_working_docs', blank=True)
    executive_documentation = models.ManyToManyField('TechnicalDocument', verbose_name='Исполнительная документация', 
                                                    related_name='project_p_executive_docs', blank=True)
    permit_documentation = models.ManyToManyField('TechnicalDocument', verbose_name='Разрешительная документация', 
                                                 related_name='project_p_permit_docs', blank=True)
    
    # Связь с СМР
    smr = models.ForeignKey(СМР, on_delete=models.CASCADE, verbose_name='СМР', related_name='pto_projects', null=True, blank=True)
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Проект-П'
        verbose_name_plural = 'Проекты-П'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.get_status_display()}"


class TechnicalDocument(models.Model):
    """Модель технического документа"""
    DOCUMENT_TYPES = [
        ('drawing', 'Чертеж'),
        ('specification', 'Спецификация'),
        ('instruction', 'Инструкция'),
        ('manual', 'Руководство'),
        ('certificate', 'Сертификат'),
        ('permit', 'Разрешение'),
        ('other', 'Прочее'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('review', 'На рассмотрении'),
        ('approved', 'Утвержден'),
        ('rejected', 'Отклонен'),
        ('archived', 'Архивирован'),
    ]
    
    title = models.CharField('Название документа', max_length=200)
    document_type = models.CharField('Тип документа', max_length=20, choices=DOCUMENT_TYPES)
    project = models.ForeignKey(ProjectP, on_delete=models.CASCADE, verbose_name='Проект-П')
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, verbose_name='Наряд на работу', null=True, blank=True)
    file = models.FileField('Файл документа', upload_to='technical_docs/')
    version = models.CharField('Версия', max_length=20, default='1.0')
    description = models.TextField('Описание', blank=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='draft')
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, 
                                   verbose_name='Утвердил', related_name='pto_approved_documents')
    approved_at = models.DateTimeField('Дата утверждения', null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Технический документ'
        verbose_name_plural = 'Технические документы'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.get_document_type_display()}"


class Drawing(models.Model):
    """Модель чертежа"""
    DRAWING_TYPES = [
        ('architectural', 'Архитектурный'),
        ('structural', 'Конструктивный'),
        ('electrical', 'Электрический'),
        ('plumbing', 'Сантехнический'),
        ('hvac', 'Вентиляция и кондиционирование'),
        ('landscape', 'Ландшафтный'),
        ('detail', 'Деталировка'),
        ('other', 'Прочее'),
    ]
    
    title = models.CharField('Название чертежа', max_length=200)
    drawing_type = models.CharField('Тип чертежа', max_length=20, choices=DRAWING_TYPES)
    project = models.ForeignKey(ProjectP, on_delete=models.CASCADE, verbose_name='Проект-П')
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, verbose_name='Наряд на работу', null=True, blank=True)
    drawing_number = models.CharField('Номер чертежа', max_length=50)
    revision = models.CharField('Редакция', max_length=10, default='A')
    scale = models.CharField('Масштаб', max_length=20, blank=True)
    file = models.FileField('Файл чертежа', upload_to='drawings/')
    description = models.TextField('Описание', blank=True)
    notes = models.TextField('Примечания', blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Чертеж'
        verbose_name_plural = 'Чертежи'
        ordering = ['-created_at']
        unique_together = ['drawing_number', 'revision']
    
    def __str__(self):
        return f"{self.drawing_number} - {self.title}"


class Specification(models.Model):
    """Модель спецификации"""
    SPECIFICATION_TYPES = [
        ('materials', 'Материалы'),
        ('equipment', 'Оборудование'),
        ('works', 'Работы'),
        ('services', 'Услуги'),
        ('other', 'Прочее'),
    ]
    
    title = models.CharField('Название спецификации', max_length=200)
    specification_type = models.CharField('Тип спецификации', max_length=20, choices=SPECIFICATION_TYPES)
    project = models.ForeignKey(ProjectP, on_delete=models.CASCADE, verbose_name='Проект-П')
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, verbose_name='Наряд на работу', null=True, blank=True)
    description = models.TextField('Описание')
    file = models.FileField('Файл спецификации', upload_to='specifications/', blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Спецификация'
        verbose_name_plural = 'Спецификации'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.get_specification_type_display()}"


class SpecificationItem(models.Model):
    """Модель позиции спецификации"""
    specification = models.ForeignKey(Specification, on_delete=models.CASCADE, verbose_name='Спецификация')
    material = models.ForeignKey(TMC, on_delete=models.CASCADE, verbose_name='Материал', null=True, blank=True)
    name = models.CharField('Наименование', max_length=200)
    description = models.TextField('Описание', blank=True)
    unit = models.CharField('Единица измерения', max_length=20)
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=2)
    price = models.DecimalField('Цена за единицу', max_digits=10, decimal_places=2, null=True, blank=True)
    total_price = models.DecimalField('Общая стоимость', max_digits=15, decimal_places=2, null=True, blank=True)
    notes = models.TextField('Примечания', blank=True)
    
    class Meta:
        verbose_name = 'Позиция спецификации'
        verbose_name_plural = 'Позиции спецификации'
        ordering = ['specification', 'name']
    
    def __str__(self):
        return f"{self.name} - {self.quantity} {self.unit}"


class QualityControl(models.Model):
    """Модель контроля качества"""
    QC_TYPES = [
        ('incoming', 'Входной контроль'),
        ('operational', 'Операционный контроль'),
        ('acceptance', 'Приемочный контроль'),
        ('final', 'Финальный контроль'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('in_progress', 'В процессе'),
        ('passed', 'Прошел'),
        ('failed', 'Не прошел'),
        ('conditional', 'Условно прошел'),
    ]
    
    title = models.CharField('Название контроля', max_length=200)
    qc_type = models.CharField('Тип контроля', max_length=20, choices=QC_TYPES)
    project = models.ForeignKey(ProjectP, on_delete=models.CASCADE, verbose_name='Проект-П')
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, verbose_name='Наряд на работу', null=True, blank=True)
    description = models.TextField('Описание')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='pending')
    planned_date = models.DateField('Планируемая дата')
    actual_date = models.DateField('Фактическая дата', null=True, blank=True)
    inspector = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, 
                                 verbose_name='Инспектор', related_name='qc_inspections')
    result = models.TextField('Результат', blank=True)
    notes = models.TextField('Примечания', blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Контроль качества'
        verbose_name_plural = 'Контроль качества'
        ordering = ['-planned_date']
    
    def __str__(self):
        return f"{self.title} - {self.get_qc_type_display()}"


class ProjectSection(models.Model):
    """Модель раздела проекта-П"""
    project = models.ForeignKey(ProjectP, on_delete=models.CASCADE, verbose_name='Проект-П', related_name='sections')
    name = models.CharField('Название раздела', max_length=200)
    description = models.TextField('Описание раздела', blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Раздел проекта-П'
        verbose_name_plural = 'Разделы проекта-П'
        ordering = ['project', 'order', 'name']
    
    def __str__(self):
        return f"{self.project.name} - {self.name}"
    



class StructuralElement(models.Model):
    """Модель конструктивного элемента"""
    section = models.ForeignKey(ProjectSection, on_delete=models.CASCADE, verbose_name='Раздел', related_name='structural_elements')
    category = models.CharField('Категория', max_length=100)
    name = models.CharField('Наименование', max_length=200)
    description = models.TextField('Описание', blank=True)
    
    # Координаты в осях
    axis_from = models.CharField('В осях от', max_length=20, blank=True, help_text='Например: А-1')
    axis_to = models.CharField('В осях до', max_length=20, blank=True, help_text='Например: Б-5')
    
    # Вертикальные отметки
    elevation_from = models.DecimalField('Вертикальная отметка от', max_digits=8, decimal_places=3, null=True, blank=True, 
                                        help_text='Например: +2.500 или -1.200')
    elevation_to = models.DecimalField('Вертикальная отметка до', max_digits=8, decimal_places=3, null=True, blank=True, 
                                      help_text='Например: +5.800 или -0.500')
    
    order = models.PositiveIntegerField('Порядок', default=0)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Конструктивный элемент'
        verbose_name_plural = 'Конструктивные элементы'
        ordering = ['section', 'order', 'name']
    
    def __str__(self):
        return f"{self.section.name} - {self.name}"
    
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
    def elevation_info(self):
        """Получить информацию об отметках в удобном формате"""
        if self.elevation_from is not None and self.elevation_to is not None:
            from_str = f"+{self.elevation_from}" if self.elevation_from >= 0 else str(self.elevation_from)
            to_str = f"+{self.elevation_to}" if self.elevation_to >= 0 else str(self.elevation_to)
            return f"{from_str} - {to_str}"
        elif self.elevation_from is not None:
            return f"+{self.elevation_from}" if self.elevation_from >= 0 else str(self.elevation_from)
        elif self.elevation_to is not None:
            return f"+{self.elevation_to}" if self.elevation_to >= 0 else str(self.elevation_to)
        return "Не указано"


class ElementMaterial(models.Model):
    """Модель материала конструктивного элемента"""
    element = models.ForeignKey(StructuralElement, on_delete=models.CASCADE, verbose_name='Конструктивный элемент', related_name='materials')
    name = models.CharField('Наименование материала', max_length=200)
    unit = models.CharField('Единица измерения', max_length=20)
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=2)
    description = models.TextField('Описание', blank=True)
    notes = models.TextField('Примечания', blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Материал элемента'
        verbose_name_plural = 'Материалы элементов'
        ordering = ['element', 'order', 'name']
    
    def __str__(self):
        return f"{self.element.name} - {self.name} ({self.quantity} {self.unit})"
