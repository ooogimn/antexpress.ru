from django.urls import path, include
from . import views

app_name = 'supply'

urlpatterns = [
    # Главная страница дашборда
    path('', views.supply_dashboard, name='supply_dashboard'),
    
    # Подмодули
    path('core/', include('supply.core.urls', namespace='core')),
    path('documents/', include('supply.documents.urls', namespace='documents')),
    path('requests/', include('supply.requests.urls', namespace='requests')),
    path('invoices/', include('supply.invoices.urls', namespace='invoices')),
    path('deliveries/', include('supply.deliveries.urls', namespace='deliveries')),
    path('reporting/', include('supply.reporting.urls', namespace='reporting')),
    path('notifications/', include('supply.notifications.urls', namespace='notifications')),
    
    # Остальные legacy пути для обратной совместимости
    path('tmc/', views.tmc_list, name='tmc_list'),
    path('tmc/<int:pk>/', views.tmc_detail, name='tmc_detail'),
    path('tmc/create/', views.tmc_create, name='tmc_create'),
    path('tmc/<int:pk>/edit/', views.tmc_edit, name='tmc_edit'),
    path('tmc/<int:pk>/delete/', views.tmc_delete, name='tmc_delete'),
    
    path('warehouses/', views.warehouse_list, name='warehouse_list'),
    path('warehouses/<int:pk>/', views.warehouse_detail, name='warehouse_detail'),
    path('warehouses/create/', views.warehouse_create, name='warehouse_create'),
    path('warehouses/<int:pk>/edit/', views.warehouse_edit, name='warehouse_edit'),
    
    path('documents_legacy/', views.document_list, name='document_list'),
    path('documents_legacy/<int:pk>/', views.document_detail, name='document_detail'),
    path('documents_legacy/create/', views.document_create, name='document_create'),
    path('documents_legacy/<int:pk>/edit/', views.document_edit, name='document_edit'),
    
    path('categories/', views.category_list, name='category_list'),
    path('categories/<int:pk>/', views.category_detail, name='category_detail'),
    
    # API endpoints
    path('api/subcategories/', views.api_subcategories, name='api_subcategories'),
    path('api/tmc-info/', views.api_tmc_info, name='api_tmc_info'),
]