from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.urls import reverse
from django.http import HttpResponseRedirect
from .models import User, UserRole, UserProfile, AccessControl, DocumentAccess, AuthSession, VerificationCode


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Админка для пользователей"""
    list_display = ['username', 'full_name', 'email', 'phone', 'telegram_id', 'yandex_email', 
                   'is_active', 'last_login_method', 'created_at']
    list_filter = ['is_active', 'is_staff', 'is_superuser', 'is_phone_verified', 
                  'is_telegram_verified', 'is_yandex_verified', 'created_at']
    search_fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'telegram_id']
    ordering = ['username']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('username', 'password', 'first_name', 'last_name', 'middle_name', 'email')
        }),
        ('Способы аутентификации', {
            'fields': ('phone', 'is_phone_verified', 'telegram_id', 'is_telegram_verified', 
                      'yandex_email', 'is_yandex_verified')
        }),
        ('Дополнительная информация', {
            'fields': ('birth_date', 'position', 'department')
        }),
        ('Разрешения', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Важные даты', {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at', 'last_login_method']
    
    def full_name(self, obj):
        return obj.full_name
    full_name.short_description = 'Полное имя'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('profile')


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    """Админка для ролей пользователей"""
    list_display = ['name', 'description', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['name']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'description', 'is_active')
        }),
        ('Разрешения', {
            'fields': ('permissions',),
            'classes': ('collapse',)
        }),
        ('Системная информация', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at']
    filter_horizontal = ['permissions']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Админка для профилей пользователей"""
    list_display = ['user', 'role', 'theme', 'language', 'email_notifications', 'telegram_notifications']
    list_filter = ['role', 'theme', 'language', 'email_notifications', 'telegram_notifications', 'sms_notifications']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']
    ordering = ['user__username']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'role', 'avatar', 'bio')
        }),
        ('Настройки уведомлений', {
            'fields': ('email_notifications', 'telegram_notifications', 'sms_notifications')
        }),
        ('Настройки интерфейса', {
            'fields': ('theme', 'language')
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']


@admin.register(AccessControl)
class AccessControlAdmin(admin.ModelAdmin):
    """Админка для контроля доступа к разделам"""
    list_display = ['name', 'section', 'role', 'access_level', 'can_view', 'can_create', 
                   'can_edit', 'can_delete', 'is_active']
    list_filter = ['section', 'access_level', 'is_active', 'created_at']
    search_fields = ['name', 'description', 'role__name']
    ordering = ['section', 'role']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'section', 'role', 'access_level', 'description', 'is_active')
        }),
        ('Детальные разрешения', {
            'fields': ('can_view', 'can_create', 'can_edit', 'can_delete', 'can_approve', 'can_export')
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('role')


@admin.register(DocumentAccess)
class DocumentAccessAdmin(admin.ModelAdmin):
    """Админка для контроля доступа к документам"""
    list_display = ['name', 'document_type', 'role', 'can_view', 'can_create', 'can_edit', 
                   'can_delete', 'can_download', 'is_active']
    list_filter = ['document_type', 'is_active', 'created_at']
    search_fields = ['name', 'description', 'role__name']
    ordering = ['document_type', 'role']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'document_type', 'role', 'description', 'is_active')
        }),
        ('Разрешения доступа', {
            'fields': ('can_view', 'can_create', 'can_edit', 'can_delete', 'can_approve', 'can_download')
        }),
        ('Ограничения', {
            'fields': ('max_file_size', 'allowed_extensions')
        }),
        ('Системная информация', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('role')


@admin.register(AuthSession)
class AuthSessionAdmin(admin.ModelAdmin):
    """Админка для сессий аутентификации"""
    list_display = ['user', 'auth_method', 'ip_address', 'device_info', 'is_active', 'created_at']
    list_filter = ['auth_method', 'is_active', 'created_at']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'ip_address']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('session_id', 'user', 'auth_method')
        }),
        ('Информация о сессии', {
            'fields': ('ip_address', 'user_agent', 'device_info')
        }),
        ('Статус', {
            'fields': ('is_active', 'expires_at')
        }),
        ('Даты', {
            'fields': ('created_at', 'last_activity'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['session_id', 'created_at', 'last_activity']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(VerificationCode)
class VerificationCodeAdmin(admin.ModelAdmin):
    """Админка для кодов верификации"""
    list_display = ['user', 'verification_type', 'target', 'code', 'is_used', 'is_expired', 'created_at']
    list_filter = ['verification_type', 'is_used', 'is_expired', 'created_at']
    search_fields = ['user__username', 'target', 'code']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'verification_type', 'target', 'code')
        }),
        ('Статус', {
            'fields': ('is_used', 'is_expired', 'used_at')
        }),
        ('Даты', {
            'fields': ('created_at', 'expires_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'used_at']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')
