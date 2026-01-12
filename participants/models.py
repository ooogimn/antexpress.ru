from django.db import models
from django.conf import settings
from django.core.validators import RegexValidator, MinValueValidator
from django.utils import timezone


"""Модель организации-контрагента"""
class Organization(models.Model):
    ORGANIZATION_TYPES = [
        ('contractor', 'Подрядчик'),
        ('supplier', 'Поставщик'),
        ('inspection', 'Инспекция'),
        ('partner', 'Партнер'),
        ('subsidiary', 'Дочерняя компания'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Активная'),
        ('inactive', 'Неактивная'),
        ('suspended', 'Приостановлена'),
        ('blacklisted', 'В черном списке'),
    ]
    
    # Основная информация
    name = models.CharField('Название организации', max_length=200)
    short_name = models.CharField('Краткое название', max_length=100, blank=True)
    organization_type = models.CharField('Тип организации', max_length=20, choices=ORGANIZATION_TYPES)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Юридическая информация
    inn = models.CharField('ИНН', max_length=12, blank=True, validators=[
        RegexValidator(regex=r'^\d{10,12}$', message='ИНН должен содержать 10 или 12 цифр')
    ])
    kpp = models.CharField('КПП', max_length=9, blank=True, validators=[
        RegexValidator(regex=r'^\d{9}$', message='КПП должен содержать 9 цифр')
    ])
    ogrn = models.CharField('ОГРН', max_length=15, blank=True, validators=[
        RegexValidator(regex=r'^\d{13,15}$', message='ОГРН должен содержать 13 или 15 цифр')
    ])
    legal_address = models.TextField('Юридический адрес', blank=True)
    actual_address = models.TextField('Фактический адрес', blank=True)
    
    # Контактная информация
    phone = models.CharField('Телефон', max_length=20, blank=True)
    email = models.EmailField('Email', blank=True)
    website = models.URLField('Веб-сайт', blank=True)
    
    # Дополнительная информация
    description = models.TextField('Описание', blank=True)
    notes = models.TextField('Примечания', blank=True)
    
    # Системная информация
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='created_organizations')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Организация'
        verbose_name_plural = 'Организации'
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    @property
    def display_name(self):
        return self.short_name if self.short_name else self.name


"""Модель сотрудника"""
class Employee(models.Model):
    EMPLOYEE_TYPES = [
        ('internal', 'Свой сотрудник'),
        ('contractor', 'Сотрудник контрагента'),
        ('freelance', 'Свободный специалист'),
        ('supervisor', 'Надзорный орган'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Активный'),
        ('inactive', 'Неактивный'),
        ('on_leave', 'В отпуске'),
        ('dismissed', 'Уволен'),
    ]
    
    # Основная информация
    first_name = models.CharField('Имя', max_length=100)
    last_name = models.CharField('Фамилия', max_length=100)
    middle_name = models.CharField('Отчество', max_length=100, blank=True)
    employee_type = models.CharField('Тип сотрудника', max_length=20, choices=EMPLOYEE_TYPES)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Организация и должность
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Организация', null=True, blank=True)
    position = models.CharField('Должность', max_length=100, blank=True)
    department = models.CharField('Подразделение', max_length=100, blank=True)
    
    # Контактная информация
    phone = models.CharField('Телефон', max_length=20, blank=True)
    email = models.EmailField('Email', blank=True)
    work_phone = models.CharField('Рабочий телефон', max_length=20, blank=True)
    work_email = models.EmailField('Рабочий email', blank=True)
    
    # Личная информация
    birth_date = models.DateField('Дата рождения', null=True, blank=True)
    photo = models.ImageField('Фото', upload_to='employees/photos/', blank=True, null=True)
    
    # Документы
    passport_series = models.CharField('Серия паспорта', max_length=4, blank=True)
    passport_number = models.CharField('Номер паспорта', max_length=6, blank=True)
    passport_issued_by = models.CharField('Кем выдан паспорт', max_length=200, blank=True)
    passport_issue_date = models.DateField('Дата выдачи паспорта', null=True, blank=True)
    
    # Дополнительная информация
    skills = models.TextField('Навыки и компетенции', blank=True)
    experience_years = models.PositiveIntegerField('Опыт работы (лет)', null=True, blank=True)
    education = models.TextField('Образование', blank=True)
    notes = models.TextField('Примечания', blank=True)
    
    # Системная информация
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='created_employees')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'
        ordering = ['last_name', 'first_name']
    
    def __str__(self):
        return f"{self.last_name} {self.first_name}"
    
    @property
    def full_name(self):
        if self.middle_name:
            return f"{self.last_name} {self.first_name} {self.middle_name}"
        return f"{self.last_name} {self.first_name}"
    
    @property
    def age(self):
        if self.birth_date:
            from datetime import date
            today = date.today()
            return today.year - self.birth_date.year - ((today.month, today.day) < (self.birth_date.month, self.birth_date.day))
        return None


"""Контакты организации"""
class OrganizationContact(models.Model):
    
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Организация', related_name='contacts')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name='Сотрудник')
    is_primary = models.BooleanField('Основной контакт', default=False)
    position = models.CharField('Должность в организации', max_length=100, blank=True)
    notes = models.TextField('Примечания', blank=True)
    
    class Meta:
        verbose_name = 'Контакт организации'
        verbose_name_plural = 'Контакты организаций'
        unique_together = ['organization', 'employee']
    
    def __str__(self):
        return f"{self.organization.name} - {self.employee.full_name}"


"""Документы организации"""
class OrganizationDocument(models.Model):
    DOCUMENT_TYPES = [
        ('license', 'Лицензия'),
        ('certificate', 'Сертификат'),
        ('contract', 'Договор'),
        ('insurance', 'Страховка'),
        ('other', 'Прочее'),
    ]
    
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Организация', related_name='documents')
    document_type = models.CharField('Тип документа', max_length=20, choices=DOCUMENT_TYPES)
    title = models.CharField('Название документа', max_length=200)
    number = models.CharField('Номер документа', max_length=100, blank=True)
    issue_date = models.DateField('Дата выдачи', null=True, blank=True)
    expiry_date = models.DateField('Дата окончания', null=True, blank=True)
    file = models.FileField('Файл документа', upload_to='organizations/documents/', blank=True)
    notes = models.TextField('Примечания', blank=True)
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='created_org_documents')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Документ организации'
        verbose_name_plural = 'Документы организаций'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.organization.name} - {self.title}"
    
    @property
    def is_expired(self):
        """Проверка истечения срока действия документа"""
        if self.expiry_date:
            return self.expiry_date < timezone.now().date()
        return False
    
    @property
    def file_extension(self):
        """Получение расширения файла"""
        if self.file and self.file.name:
            return self.file.name.split('.')[-1].lower()
        return None
    
    @property
    def file_type(self):
        """Определение типа файла"""
        if not self.file:
            return 'unknown'
        
        extension = self.file_extension
        if extension in ['doc', 'docx']:
            return 'word'
        elif extension in ['xls', 'xlsx']:
            return 'excel'
        elif extension == 'pdf':
            return 'pdf'
        else:
            return 'unknown'
    
    @property
    def file_icon(self):
        """Получение иконки для типа файла"""
        file_type = self.file_type
        icons = {
            'word': '📄',
            'excel': '📊',
            'pdf': '📋',
            'unknown': '📎'
        }
        return icons.get(file_type, '📎')
    
    @property
    def file_type_display(self):
        """Отображаемое название типа файла"""
        file_type = self.file_type
        types = {
            'word': 'Word документ',
            'excel': 'Excel таблица',
            'pdf': 'PDF документ',
            'unknown': 'Документ'
        }
        return types.get(file_type, 'Документ')


"""Документы сотрудника"""
class EmployeeDocument(models.Model):
    DOCUMENT_TYPES = [
        ('passport', 'Паспорт'),
        ('contract', 'Трудовой договор'),
        ('certificate', 'Сертификат'),
        ('diploma', 'Диплом'),
        ('photo', 'Фотография'),
        ('other', 'Прочее'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name='Сотрудник', related_name='documents')
    document_type = models.CharField('Тип документа', max_length=20, choices=DOCUMENT_TYPES)
    title = models.CharField('Название документа', max_length=200)
    number = models.CharField('Номер документа', max_length=100, blank=True)
    issue_date = models.DateField('Дата выдачи', null=True, blank=True)
    expiry_date = models.DateField('Дата окончания', null=True, blank=True)
    file = models.FileField('Файл документа', upload_to='employees/documents/', blank=True)
    notes = models.TextField('Примечания', blank=True)
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='created_employee_documents')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Документ сотрудника'
        verbose_name_plural = 'Документы сотрудников'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.employee.full_name} - {self.title}"
    
    @property
    def is_expired(self):
        """Проверка истечения срока действия документа"""
        if self.expiry_date:
            return self.expiry_date < timezone.now().date()
        return False
    
    @property
    def file_extension(self):
        """Получение расширения файла"""
        if self.file and self.file.name:
            return self.file.name.split('.')[-1].lower()
        return None
    
    @property
    def file_type(self):
        """Определение типа файла"""
        if not self.file:
            return 'unknown'
        
        extension = self.file_extension
        if extension in ['doc', 'docx']:
            return 'word'
        elif extension in ['xls', 'xlsx']:
            return 'excel'
        elif extension == 'pdf':
            return 'pdf'
        elif extension in ['jpg', 'jpeg', 'png', 'gif']:
            return 'image'
        else:
            return 'unknown'
    
    @property
    def file_icon(self):
        """Получение иконки для типа файла"""
        file_type = self.file_type
        icons = {
            'word': '📄',
            'excel': '📊',
            'pdf': '📋',
            'image': '🖼️',
            'unknown': '📎'
        }
        return icons.get(file_type, '📎')
    
    @property
    def file_type_display(self):
        """Отображаемое название типа файла"""
        file_type = self.file_type
        types = {
            'word': 'Word документ',
            'excel': 'Excel таблица',
            'pdf': 'PDF документ',
            'image': 'Изображение',
            'unknown': 'Документ'
        }
        return types.get(file_type, 'Документ')

   
"""Участие сотрудника в проекте СМР"""
class ProjectParticipation(models.Model):
    ROLE_CHOICES = [
        ('manager', 'Руководитель'),
        ('engineer', 'Инженер'),
        ('worker', 'Рабочий'),
        ('supervisor', 'Надзор'),
        ('specialist', 'Специалист'),
        ('other', 'Прочее'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name='Сотрудник', related_name='project_participations')
    smr_project = models.ForeignKey('production.СМР', on_delete=models.CASCADE, verbose_name='Проект СМР', related_name='employee_participations')
    role = models.CharField('Роль в проекте', max_length=20, choices=ROLE_CHOICES, default='specialist')
    start_date = models.DateField('Дата начала участия', null=True, blank=True)
    end_date = models.DateField('Дата окончания участия', null=True, blank=True)
    is_active = models.BooleanField('Активное участие', default=True)
    notes = models.TextField('Примечания', blank=True)
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='created_project_participations')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Участие сотрудника в проекте'
        verbose_name_plural = 'Участия сотрудников в проектах'
        unique_together = ['employee', 'smr_project']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.employee.full_name} - {self.smr_project.name} ({self.get_role_display()})"
    
    @property
    def duration_days(self):
        """Количество дней участия в проекте"""
        if self.start_date and self.end_date:
            return (self.end_date - self.start_date).days
        elif self.start_date:
            from datetime import date
            return (date.today() - self.start_date).days
        return 0


"""Участие организации в проекте СМР"""
class OrganizationProjectParticipation(models.Model):
    ROLE_CHOICES = [
        ('general_contractor', 'Генеральный подрядчик'),
        ('subcontractor', 'Субподрядчик'),
        ('supplier', 'Поставщик'),
        ('designer', 'Проектировщик'),
        ('supervisor', 'Надзор'),
        ('inspector', 'Инспекция'),
        ('other', 'Прочее'),
    ]
    
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Организация', related_name='project_participations')
    smr_project = models.ForeignKey('production.СМР', on_delete=models.CASCADE, verbose_name='Проект СМР', related_name='organization_participations')
    role = models.CharField('Роль в проекте', max_length=20, choices=ROLE_CHOICES, default='subcontractor')
    contract_number = models.CharField('Номер договора', max_length=100, blank=True)
    contract_date = models.DateField('Дата договора', null=True, blank=True)
    contract_amount = models.DecimalField('Сумма договора', max_digits=15, decimal_places=2, null=True, blank=True)
    start_date = models.DateField('Дата начала работ', null=True, blank=True)
    end_date = models.DateField('Дата окончания работ', null=True, blank=True)
    is_active = models.BooleanField('Активное участие', default=True)
    notes = models.TextField('Примечания', blank=True)
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='created_org_project_participations')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Участие организации в проекте'
        verbose_name_plural = 'Участия организаций в проектах'
        unique_together = ['organization', 'smr_project']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.organization.name} - {self.smr_project.name} ({self.get_role_display()})"
    
    @property
    def duration_days(self):
        """Количество дней участия в проекте"""
        if self.start_date and self.end_date:
            return (self.end_date - self.start_date).days
        elif self.start_date:
            from datetime import date
            return (date.today() - self.start_date).days
        return 0

"""Табель учета рабочего времени по проекту СМР"""
class TimeSheet(models.Model):
    smr_project = models.ForeignKey('production.СМР', on_delete=models.CASCADE, verbose_name='Проект СМР', related_name='time_sheets')
    month = models.PositiveIntegerField('Месяц', validators=[MinValueValidator(1), MinValueValidator(12)])
    year = models.PositiveIntegerField('Год')
    is_closed = models.BooleanField('Табель закрыт', default=False)
    notes = models.TextField('Примечания', blank=True)
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Создал', related_name='created_time_sheets')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Табель учета рабочего времени'
        verbose_name_plural = 'Табели учета рабочего времени'
        unique_together = ['smr_project', 'month', 'year']
        ordering = ['-year', '-month']
    
    def __str__(self):
        return f"Табель {self.smr_project.name} - {self.month}/{self.year}"
    
    @property
    def month_name(self):
        """Название месяца на русском"""
        month_names = [
            '', 'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
            'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'
        ]
        return month_names[self.month]
    
    @property
    def days_in_month(self):
        """Количество дней в месяце"""
        import calendar
        return calendar.monthrange(self.year, self.month)[1]

"""Запись в табеле для конкретного сотрудника"""
class TimeSheetEntry(models.Model):
    time_sheet = models.ForeignKey(TimeSheet, on_delete=models.CASCADE, verbose_name='Табель', related_name='entries')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name='Сотрудник', related_name='time_sheet_entries')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, verbose_name='Организация', related_name='time_sheet_entries')
    
    # Данные по дням месяца (храним как JSON для гибкости)
    daily_records = models.JSONField('Записи по дням', default=dict, help_text='Формат: {"1": {"arrival": "08:00", "departure": "17:00", "hours": 8, "notes": "..."}}')
    
    total_hours = models.DecimalField('Общее количество часов', max_digits=5, decimal_places=2, default=0)
    total_days = models.PositiveIntegerField('Общее количество дней', default=0)
    
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Запись в табеле'
        verbose_name_plural = 'Записи в табеле'
        unique_together = ['time_sheet', 'employee']
        ordering = ['employee__last_name', 'employee__first_name']
    
    def __str__(self):
        return f"{self.employee.full_name} - {self.time_sheet}"
    
    def calculate_totals(self):
        """Пересчет общих показателей"""
        total_hours = 0
        total_days = 0
        
        for day_data in self.daily_records.values():
            if isinstance(day_data, dict) and 'hours' in day_data:
                try:
                    hours = float(day_data['hours'])
                    if hours > 0:
                        total_hours += hours
                        total_days += 1
                except (ValueError, TypeError):
                    continue
        
        self.total_hours = total_hours
        self.total_days = total_days
        self.save(update_fields=['total_hours', 'total_days'])
    
    def get_day_record(self, day):
        """Получить запись за конкретный день"""
        return self.daily_records.get(str(day), {})
    
    def set_day_record(self, day, arrival=None, departure=None, hours=None, notes=None):
        """Установить запись за конкретный день"""
        day_str = str(day)
        if day_str not in self.daily_records:
            self.daily_records[day_str] = {}
        
        if arrival is not None:
            self.daily_records[day_str]['arrival'] = arrival
        if departure is not None:
            self.daily_records[day_str]['departure'] = departure
        if hours is not None:
            self.daily_records[day_str]['hours'] = hours
        if notes is not None:
            self.daily_records[day_str]['notes'] = notes
        
        self.save(update_fields=['daily_records'])
        self.calculate_totals()
