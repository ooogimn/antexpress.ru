from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.core.validators import RegexValidator
from django.utils import timezone
import uuid

"""Расширенная модель пользователя с поддержкой различных способов аутентификации"""
class User(AbstractUser):
    
    # Основные поля для аутентификации
    phone = models.CharField('Телефон', max_length=20, blank=True, validators=[
        RegexValidator(regex=r'^\+7\d{10}$', message='Телефон должен быть в формате +7XXXXXXXXXX')
    ])
    telegram_id = models.BigIntegerField('ID в Telegram', null=True, blank=True, unique=True)
    yandex_email = models.EmailField('Яндекс почта', blank=True)
    
    # Дополнительная информация
    middle_name = models.CharField('Отчество', max_length=150, blank=True)
    birth_date = models.DateField('Дата рождения', null=True, blank=True)
    position = models.CharField('Должность', max_length=100, blank=True)
    department = models.CharField('Подразделение', max_length=100, blank=True)
    
    # Статус и настройки
    is_phone_verified = models.BooleanField('Телефон подтвержден', default=False)
    is_telegram_verified = models.BooleanField('Telegram подтвержден', default=False)
    is_yandex_verified = models.BooleanField('Яндекс почта подтверждена', default=False)
    
    # Системные поля
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    last_login_method = models.CharField('Последний способ входа', max_length=20, blank=True)
    
    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['username']
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.username})"
    
    @property
    def full_name(self):
        """Полное имя с отчеством"""
        if self.middle_name:
            return f"{self.last_name} {self.first_name} {self.middle_name}"
        return f"{self.last_name} {self.first_name}"
    
    @property
    def available_auth_methods(self):
        """Доступные способы аутентификации"""
        methods = []
        if self.phone and self.is_phone_verified:
            methods.append('phone')
        if self.telegram_id and self.is_telegram_verified:
            methods.append('telegram')
        if self.yandex_email and self.is_yandex_verified:
            methods.append('yandex')
        if self.username:
            methods.append('username')
        return methods

"""Роли пользователей"""
class UserRole(models.Model):
    name = models.CharField('Название роли', max_length=100, unique=True)
    description = models.TextField('Описание роли', blank=True)
    permissions = models.ManyToManyField(Permission, verbose_name='Разрешения', blank=True)
    is_active = models.BooleanField('Активна', default=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Роль пользователя'
        verbose_name_plural = 'Роли пользователей'
        ordering = ['name']
    
    def __str__(self):
        return self.name

"""Профиль пользователя с дополнительными настройками"""
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.ForeignKey(UserRole, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Роль')
    
    # Настройки уведомлений
    email_notifications = models.BooleanField('Email уведомления', default=True)
    telegram_notifications = models.BooleanField('Telegram уведомления', default=True)
    sms_notifications = models.BooleanField('SMS уведомления', default=False)
    
    # Настройки интерфейса
    theme = models.CharField('Тема оформления', max_length=20, choices=[
        ('light', 'Светлая'),
        ('dark', 'Темная'),
        ('auto', 'Автоматически'),
    ], default='light')
    language = models.CharField('Язык интерфейса', max_length=10, choices=[
        ('ru', 'Русский'),
        ('en', 'English'),
    ], default='ru')
    
    # Дополнительная информация
    avatar = models.ImageField('Аватар', upload_to='avatars/', blank=True, null=True)
    bio = models.TextField('О себе', blank=True)
    
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'
    
    def __str__(self):
        return f"Профиль {self.user.username}"

"""Система контроля доступа к разделам и документам"""
class AccessControl(models.Model):
    SECTION_CHOICES = [
        ('supply', 'Снабжение'),
        ('production', 'Производство'),
        ('participants', 'Участники'),
        ('finance', 'Финансы'),
        ('pto', 'ПТО'),
        ('lawyers', 'Юридический отдел'),
        ('telegram_bot', 'Telegram бот'),
        ('admin', 'Администрирование'),
    ]
    
    ACCESS_LEVELS = [
        ('none', 'Нет доступа'),
        ('read', 'Только просмотр'),
        ('write', 'Просмотр и редактирование'),
        ('admin', 'Полный доступ'),
    ]
    
    name = models.CharField('Название правила', max_length=200)
    section = models.CharField('Раздел', max_length=20, choices=SECTION_CHOICES)
    role = models.ForeignKey(UserRole, on_delete=models.CASCADE, verbose_name='Роль')
    access_level = models.CharField('Уровень доступа', max_length=20, choices=ACCESS_LEVELS, default='read')
    
    # Детальные настройки
    can_view = models.BooleanField('Может просматривать', default=True)
    can_create = models.BooleanField('Может создавать', default=False)
    can_edit = models.BooleanField('Может редактировать', default=False)
    can_delete = models.BooleanField('Может удалять', default=False)
    can_approve = models.BooleanField('Может утверждать', default=False)
    can_export = models.BooleanField('Может экспортировать', default=False)
    
    # Дополнительные настройки
    is_active = models.BooleanField('Активно', default=True)
    description = models.TextField('Описание', blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Правило доступа'
        verbose_name_plural = 'Правила доступа'
        unique_together = ['section', 'role']
        ordering = ['section', 'role']
    
    def __str__(self):
        return f"{self.get_section_display()} - {self.role.name} ({self.get_access_level_display()})"

"""Контроль доступа к конкретным документам"""
class DocumentAccess(models.Model):
    DOCUMENT_TYPES = [
        ('contract', 'Договор'),
        ('invoice', 'Счет'),
        ('specification', 'Спецификация'),
        ('drawing', 'Чертеж'),
        ('technical_document', 'Технический документ'),
        ('legal_document', 'Юридический документ'),
        ('organization_document', 'Документ организации'),
        ('employee_document', 'Документ сотрудника'),
        ('other', 'Прочее'),
    ]
    
    name = models.CharField('Название правила', max_length=200)
    document_type = models.CharField('Тип документа', max_length=25, choices=DOCUMENT_TYPES)
    role = models.ForeignKey(UserRole, on_delete=models.CASCADE, verbose_name='Роль')
    
    # Настройки доступа
    can_view = models.BooleanField('Может просматривать', default=True)
    can_create = models.BooleanField('Может создавать', default=False)
    can_edit = models.BooleanField('Может редактировать', default=False)
    can_delete = models.BooleanField('Может удалять', default=False)
    can_approve = models.BooleanField('Может утверждать', default=False)
    can_download = models.BooleanField('Может скачивать', default=True)
    
    # Ограничения
    max_file_size = models.IntegerField('Максимальный размер файла (МБ)', default=10)
    allowed_extensions = models.CharField('Разрешенные расширения', max_length=200, 
                                         default='pdf,doc,docx,xls,xlsx,jpg,jpeg,png',
                                         help_text='Разделяйте запятыми')
    
    is_active = models.BooleanField('Активно', default=True)
    description = models.TextField('Описание', blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Доступ к документам'
        verbose_name_plural = 'Доступ к документам'
        unique_together = ['document_type', 'role']
        ordering = ['document_type', 'role']
    
    def __str__(self):
        return f"{self.get_document_type_display()} - {self.role.name}"

"""Сессии аутентификации для отслеживания входов"""
class AuthSession(models.Model):
    AUTH_METHODS = [
        ('username', 'Логин/пароль'),
        ('phone', 'Телефон'),
        ('telegram', 'Telegram'),
        ('yandex', 'Яндекс'),
    ]
    
    session_id = models.UUIDField('ID сессии', default=uuid.uuid4, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    auth_method = models.CharField('Способ аутентификации', max_length=20, choices=AUTH_METHODS)
    
    # Информация о сессии
    ip_address = models.GenericIPAddressField('IP адрес', null=True, blank=True)
    user_agent = models.TextField('User Agent', blank=True)
    device_info = models.CharField('Информация об устройстве', max_length=200, blank=True)
    
    # Статус сессии
    is_active = models.BooleanField('Активна', default=True)
    expires_at = models.DateTimeField('Истекает', null=True, blank=True)
    
    # Даты
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    last_activity = models.DateTimeField('Последняя активность', auto_now=True)
    
    class Meta:
        verbose_name = 'Сессия аутентификации'
        verbose_name_plural = 'Сессии аутентификации'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_auth_method_display()} ({self.created_at.strftime('%d.%m.%Y %H:%M')})"

"""Коды верификации для различных способов аутентификации"""
class VerificationCode(models.Model):
    VERIFICATION_TYPES = [
        ('phone', 'Телефон'),
        ('telegram', 'Telegram'),
        ('yandex', 'Яндекс'),
        ('email', 'Email'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    verification_type = models.CharField('Тип верификации', max_length=20, choices=VERIFICATION_TYPES)
    code = models.CharField('Код', max_length=10)
    target = models.CharField('Цель (телефон/email)', max_length=100)
    
    # Статус
    is_used = models.BooleanField('Использован', default=False)
    is_expired = models.BooleanField('Истек', default=False)
    
    # Даты
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    expires_at = models.DateTimeField('Истекает', null=True, blank=True)
    used_at = models.DateTimeField('Дата использования', null=True, blank=True)
    
    class Meta:
        verbose_name = 'Код верификации'
        verbose_name_plural = 'Коды верификации'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_verification_type_display()} ({self.code})"
    
    def is_valid(self):
        """Проверка валидности кода"""
        if self.is_used or self.is_expired:
            return False
        if self.expires_at and timezone.now() > self.expires_at:
            self.is_expired = True
            self.save()
            return False
        return True
