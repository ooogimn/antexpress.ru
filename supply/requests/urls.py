from django.urls import path
from . import views
from . import document_views

app_name = 'requests'

urlpatterns = [
    # Заявки на поставку
    path('', views.request_list, name='request_list'),
    path('<int:pk>/', views.request_detail, name='request_detail'),
    path('create/', views.request_create, name='request_create'),
    path('<int:pk>/edit/', views.request_edit, name='request_edit'),
    path('<int:pk>/delete/', views.request_delete, name='request_delete'),
    
    # Управление заявками
    path('<int:pk>/submit/', views.request_submit, name='request_submit'),
    path('<int:pk>/approve/', views.request_approve, name='request_approve'),
    path('<int:pk>/reject/', views.request_reject, name='request_reject'),
    path('<int:pk>/start-work/', views.request_start_work, name='request_start_work'),
    
    # Позиции заявок
    path('<int:request_pk>/items/create/', views.request_item_create, name='request_item_create'),
    path('items/<int:pk>/edit/', views.request_item_edit, name='request_item_edit'),
    path('items/<int:pk>/delete/', views.request_item_delete, name='request_item_delete'),
    
    # Специальные списки
    path('my/', views.my_requests, name='my_requests'),
    path('pending-approvals/', views.pending_approvals, name='pending_approvals'),
    
    # Документы позиций
    path('items/<int:item_pk>/upload-document/', document_views.upload_document, name='upload_document'),
    path('documents/<int:document_pk>/delete/', document_views.delete_document, name='delete_document'),
    path('<int:pk>/complete/', document_views.complete_request, name='complete_request'),
    
    # API endpoints
    path('api/request-status/', views.api_request_status, name='api_request_status'),
    
    # Экспорт
    path('<int:pk>/export-excel/', views.request_export_excel, name='request_export_excel'),
    path('<int:pk>/export-pdf/', views.request_export_pdf, name='request_export_pdf'),
    path('export-excel/', views.request_list_export_excel, name='request_list_export_excel'),
    path('export-pdf/', views.request_list_export_pdf, name='request_list_export_pdf'),
    
    # Архив
    path('archive/', views.archive_view, name='archive'),
]
