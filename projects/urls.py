from django.urls import path
from . import views

app_name = 'projects'

urlpatterns = [
    # Список всех проектов
    path('', views.projects_list, name='projects_list'),
    
    # Детальная информация о проекте
    path('<int:project_id>/', views.project_detail, name='project_detail'),
    
    # Табель учета рабочего времени (сначала более специфичный маршрут)
    path('<int:project_id>/timesheet/<int:timesheet_id>/', views.project_timesheet, name='project_timesheet_edit'),
    path('<int:project_id>/timesheet/', views.project_timesheet, name='project_timesheet'),
    
    # Управление записями табеля
    path('<int:project_id>/timesheet/<int:timesheet_id>/create-entry/', views.create_timesheet_entry, name='create_timesheet_entry'),
    path('<int:project_id>/timesheet/<int:timesheet_id>/delete-entry/<int:entry_id>/', views.delete_timesheet_entry, name='delete_timesheet_entry'),
]
