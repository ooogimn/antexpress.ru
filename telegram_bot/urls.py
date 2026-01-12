from django.urls import path
from . import views

app_name = 'telegram_bot'

urlpatterns = [
    # Дашборд
    path('', views.bot_dashboard, name='dashboard'),
    
    # Пользователи бота
    path('users/', views.bot_users, name='bot_users'),
    
    # Уведомления
    path('notifications/', views.bot_notifications, name='bot_notifications'),
    
    # Сессии
    path('sessions/', views.bot_sessions, name='bot_sessions'),
    
    # Отправка уведомлений
    path('send-notification/', views.send_notification, name='send_notification'),
    
    # Настройки
    path('settings/', views.bot_settings, name='bot_settings'),
    
    # API
    path('api/users/', views.api_users, name='api_users'),
    path('api/notifications-stats/', views.api_notifications_stats, name='api_notifications_stats'),
    path('api/recent-activity/', views.api_recent_activity, name='api_recent_activity'),
    
    # Webhook для Telegram
    path('webhook/', views.webhook, name='webhook'),
] 