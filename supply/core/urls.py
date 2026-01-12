from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # TMC (Товарно-материальные ценности)
    path('tmc/', views.tmc_list, name='tmc_list'),
    path('tmc/<int:pk>/', views.tmc_detail, name='tmc_detail'),
    path('tmc/create/', views.tmc_create, name='tmc_create'),
    path('tmc/<int:pk>/edit/', views.tmc_edit, name='tmc_edit'),
    path('tmc/<int:pk>/delete/', views.tmc_delete, name='tmc_delete'),
    
    # Категории ТМЦ
    path('categories/', views.category_list, name='category_list'),
    path('categories/<int:pk>/', views.category_detail, name='category_detail'),
    path('categories/create/', views.category_create, name='category_create'),
    
    # Склады
    path('warehouses/', views.warehouse_list, name='warehouse_list'),
    path('warehouses/<int:pk>/', views.warehouse_detail, name='warehouse_detail'),
    path('warehouses/create/', views.warehouse_create, name='warehouse_create'),
    path('warehouses/<int:pk>/edit/', views.warehouse_edit, name='warehouse_edit'),
    
    # API endpoints
    path('api/subcategories/', views.api_subcategories, name='api_subcategories'),
    path('api/subcategories-list/', views.api_subcategories_list, name='api_subcategories_list'),
    path('api/tmc-info/', views.api_tmc_info, name='api_tmc_info'),
    path('api/tmc-list/', views.api_tmc_list, name='api_tmc_list'),
    path('api/quick-tmc-create/', views.api_quick_tmc_create, name='api_quick_tmc_create'),
]


