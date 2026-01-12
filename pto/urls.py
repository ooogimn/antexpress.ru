from django.urls import path
from . import views

app_name = 'pto'

urlpatterns = [
    # Дашборд
    path('', views.pto_dashboard, name='dashboard'),
    
    # Проекты-П
    path('projects/', views.project_list, name='project_list'),
    path('projects/create/', views.project_create, name='project_create'),
    path('projects/<int:pk>/', views.project_detail, name='project_detail'),
    path('projects/<int:pk>/edit/', views.project_edit, name='project_edit'),
    path('projects/<int:pk>/delete/', views.project_delete, name='project_delete'),
    
    # Технические документы
    path('documents/', views.technical_document_list, name='technical_document_list'),
    path('documents/<int:pk>/', views.technical_document_detail, name='technical_document_detail'),
    
    # Чертежи
    path('drawings/', views.drawing_list, name='drawing_list'),
    path('drawings/<int:pk>/', views.drawing_detail, name='drawing_detail'),
    
    # Спецификации
    path('specifications/', views.specification_list, name='specification_list'),
    path('specifications/<int:pk>/', views.specification_detail, name='specification_detail'),
    
    # Контроль качества
    path('quality-control/', views.quality_control_list, name='quality_control_list'),
    path('quality-control/<int:pk>/', views.quality_control_detail, name='quality_control_detail'),
    
    # Структура проекта
    path('projects/<int:project_pk>/structure/', views.project_structure, name='project_structure'),
    path('projects/<int:project_pk>/sections/create/', views.section_create, name='section_create'),
    path('projects/<int:project_pk>/sections/<int:pk>/edit/', views.section_edit, name='section_edit'),
    path('projects/<int:project_pk>/sections/<int:pk>/delete/', views.section_delete, name='section_delete'),
    path('projects/<int:project_pk>/sections/<int:section_pk>/elements/create/', views.element_create, name='element_create'),
    path('projects/<int:project_pk>/sections/<int:section_pk>/elements/<int:pk>/edit/', views.element_edit, name='element_edit'),
    path('projects/<int:project_pk>/sections/<int:section_pk>/elements/<int:pk>/delete/', views.element_delete, name='element_delete'),
    path('projects/<int:project_pk>/sections/<int:section_pk>/elements/<int:element_pk>/materials/create/', views.material_create, name='material_create'),
    path('projects/<int:project_pk>/sections/<int:section_pk>/elements/<int:element_pk>/materials/<int:pk>/edit/', views.material_edit, name='material_edit'),
    path('projects/<int:project_pk>/sections/<int:section_pk>/elements/<int:element_pk>/materials/<int:pk>/delete/', views.material_delete, name='material_delete'),
] 