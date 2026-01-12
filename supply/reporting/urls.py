from django.urls import path
from . import views

app_name = 'reporting'

urlpatterns = [
    # Отчеты
    path('', views.report_list, name='report_list'),
    path('<int:pk>/', views.report_detail, name='report_detail'),
    path('create/', views.report_create, name='report_create'),
    path('<int:pk>/edit/', views.report_edit, name='report_edit'),
    path('<int:pk>/delete/', views.report_delete, name='report_delete'),
    path('<int:pk>/generate/', views.report_generate, name='report_generate'),
    
    # Дашборды
    path('dashboards/', views.dashboard_list, name='dashboard_list'),
    path('dashboards/<int:pk>/', views.dashboard_detail, name='dashboard_detail'),
    path('dashboards/create/', views.dashboard_create, name='dashboard_create'),
    path('dashboards/<int:pk>/edit/', views.dashboard_edit, name='dashboard_edit'),
    
    # Виджеты дашбордов
    path('dashboards/<int:dashboard_pk>/widgets/create/', views.widget_create, name='widget_create'),
    path('widgets/<int:pk>/edit/', views.widget_edit, name='widget_edit'),
    path('widgets/<int:pk>/delete/', views.widget_delete, name='widget_delete'),
    
    # Расписания отчетов
    path('schedules/', views.schedule_list, name='schedule_list'),
    path('schedules/create/', views.schedule_create, name='schedule_create'),
    path('schedules/<int:pk>/edit/', views.schedule_edit, name='schedule_edit'),
]
