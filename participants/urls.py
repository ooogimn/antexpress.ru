from django.urls import path
from . import views

app_name = 'participants'

urlpatterns = [
    path('', views.participants_dashboard, name='dashboard'),
    path('organizations/', views.organization_list, name='organization_list'),
    path('organizations/<int:pk>/', views.organization_detail, name='organization_detail'),
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/<int:pk>/', views.employee_detail, name='employee_detail'),
    path('organization-cards/', views.organization_cards, name='organization_cards'),
    path('organization-cards/<int:pk>/', views.organization_card_detail, name='organization_card_detail'),
    
    # Формы для организаций
    path('organizations/create/', views.organization_create, name='organization_create'),
    path('organizations/<int:pk>/edit/', views.organization_edit, name='organization_edit'),
    path('organizations/<int:pk>/delete/', views.organization_delete, name='organization_delete'),
    
    # Управление сотрудниками организации
    path('organizations/<int:org_pk>/employees/', views.organization_employees, name='organization_employees'),
    path('organizations/<int:org_pk>/employees/create/', views.organization_employee_create, name='organization_employee_create'),
    path('organizations/<int:org_pk>/employees/<int:pk>/edit/', views.organization_employee_edit, name='organization_employee_edit'),
    path('organizations/<int:org_pk>/employees/<int:pk>/delete/', views.organization_employee_delete, name='organization_employee_delete'),
    
    # Формы для сотрудников
    path('employees/create/', views.employee_create, name='employee_create'),
    path('employees/<int:pk>/edit/', views.employee_edit, name='employee_edit'),
    path('employees/<int:pk>/delete/', views.employee_delete, name='employee_delete'),
    
    # Формы для документов организаций
    path('organizations/<int:org_pk>/documents/create/', views.organization_document_create, name='organization_document_create'),
    path('organizations/documents/<int:pk>/edit/', views.organization_document_edit, name='organization_document_edit'),
    path('organizations/documents/<int:pk>/delete/', views.organization_document_delete, name='organization_document_delete'),
    
    # Формы для контактов организаций
    path('organizations/<int:org_pk>/contacts/create/', views.organization_contact_create, name='organization_contact_create'),
    path('organizations/contacts/<int:pk>/edit/', views.organization_contact_edit, name='organization_contact_edit'),
    path('organizations/contacts/<int:pk>/delete/', views.organization_contact_delete, name='organization_contact_delete'),
    
    # Формы для документов сотрудников
    path('employees/<int:emp_pk>/documents/create/', views.employee_document_create, name='employee_document_create'),
    path('employees/documents/<int:pk>/edit/', views.employee_document_edit, name='employee_document_edit'),
    path('employees/documents/<int:pk>/delete/', views.employee_document_delete, name='employee_document_delete'),
    
    # Управление участием сотрудников в проектах СМР
    path('employees/<int:employee_id>/projects/', views.employee_project_participation_list, name='employee_project_participation_list'),
    path('employees/<int:employee_id>/projects/create/', views.employee_project_participation_create, name='employee_project_participation_create'),
    path('employees/projects/<int:participation_id>/edit/', views.employee_project_participation_edit, name='employee_project_participation_edit'),
    path('employees/projects/<int:participation_id>/delete/', views.employee_project_participation_delete, name='employee_project_participation_delete'),
    
    # Управление участием организаций в проектах СМР
    path('organizations/<int:organization_id>/projects/', views.organization_project_participation_list, name='organization_project_participation_list'),
    path('organizations/<int:organization_id>/projects/create/', views.organization_project_participation_create, name='organization_project_participation_create'),
    path('organizations/projects/<int:participation_id>/edit/', views.organization_project_participation_edit, name='organization_project_participation_edit'),
    path('organizations/projects/<int:participation_id>/delete/', views.organization_project_participation_delete, name='organization_project_participation_delete'),
] 