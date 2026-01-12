from django.contrib import admin
from .models import TelegramUser, BotCommand, BotNotification, BotSession


@admin.register(TelegramUser)
class TelegramUserAdmin(admin.ModelAdmin):
    list_display = ['user_id', 'username', 'first_name', 'last_name', 'django_user', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['user_id', 'username', 'first_name', 'last_name']
    ordering = ['-created_at']


@admin.register(BotCommand)
class BotCommandAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'handler_function', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['name']


@admin.register(BotNotification)
class BotNotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'notification_type', 'title', 'is_sent', 'created_at']
    list_filter = ['notification_type', 'is_sent', 'created_at']
    search_fields = ['title', 'message', 'user__username']
    ordering = ['-created_at']
    readonly_fields = ['sent_at']


@admin.register(BotSession)
class BotSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'current_state', 'last_activity', 'created_at']
    list_filter = ['current_state', 'created_at']
    search_fields = ['user__username', 'current_state']
    ordering = ['-last_activity'] 