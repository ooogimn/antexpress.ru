from django.urls import path
from . import views

app_name = 'documents'

urlpatterns = [
    # Документы
    path('', views.document_list, name='document_list'),
    path('<int:pk>/', views.document_detail, name='document_detail'),
    path('create/', views.document_create, name='document_create'),
    path('<int:pk>/edit/', views.document_edit, name='document_edit'),
    path('<int:pk>/delete/', views.document_delete, name='document_delete'),
    path('<int:pk>/approve/', views.document_approve, name='document_approve'),
    
    # Типы документов
    path('types/', views.document_type_list, name='document_type_list'),
    path('types/create/', views.document_type_create, name='document_type_create'),
    path('types/<int:pk>/edit/', views.document_type_edit, name='document_type_edit'),
    
    # ТМЦ у контрагентов
    path('contractor-tmc/', views.contractor_tmc_list, name='contractor_tmc_list'),
    path('contractor-tmc/create/', views.contractor_tmc_create, name='contractor_tmc_create'),
    path('contractor-tmc/<int:pk>/edit/', views.contractor_tmc_edit, name='contractor_tmc_edit'),
    path('contractor-tmc/<int:pk>/delete/', views.contractor_tmc_delete, name='contractor_tmc_delete'),
    
    # API endpoints
    path('api/document-types/', views.api_document_types, name='api_document_types'),
    path('api/contractor-tmc/', views.api_contractor_tmc, name='api_contractor_tmc'),
]
