from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    # Уведомления
    path('', views.notification_list, name='notification_list'),
    path('<int:pk>/', views.notification_detail, name='notification_detail'),
    path('create/', views.notification_create, name='notification_create'),
    path('<int:pk>/delete/', views.notification_delete, name='notification_delete'),
    path('<int:pk>/mark-read/', views.notification_mark_read, name='notification_mark_read'),
    path('mark-all-read/', views.notification_mark_all_read, name='notification_mark_all_read'),
    
    # Шаблоны уведомлений
    path('templates/', views.template_list, name='template_list'),
    path('templates/<int:pk>/', views.template_detail, name='template_detail'),
    path('templates/create/', views.template_create, name='template_create'),
    path('templates/<int:pk>/edit/', views.template_edit, name='template_edit'),
    path('templates/<int:pk>/delete/', views.template_delete, name='template_delete'),
    
    # Правила уведомлений
    path('rules/', views.rule_list, name='rule_list'),
    path('rules/create/', views.rule_create, name='rule_create'),
    path('rules/<int:pk>/edit/', views.rule_edit, name='rule_edit'),
    path('rules/<int:pk>/delete/', views.rule_delete, name='rule_delete'),
    
    # Настройки пользователя
    path('settings/', views.user_settings, name='user_settings'),
    
    # API endpoints
    path('api/unread-count/', views.api_unread_count, name='api_unread_count'),
    path('api/latest/', views.api_latest_notifications, name='api_latest_notifications'),
    
    # Журнал событий
    path('activity/', views.activity_log_list, name='activity_log_list'),
    path('activity/<int:pk>/', views.activity_log_detail, name='activity_log_detail'),
    path('api/recent-activities/', views.recent_activities_api, name='recent_activities_api'),
]
