from django.urls import path
from . import views

app_name = 'finance'

urlpatterns = [
    # Дашборд
    path('', views.finance_dashboard, name='dashboard'),
    
    # Бюджеты (CRUD)
    path('budgets/', views.budget_list, name='budget_list'),
    path('budgets/create/', views.budget_create, name='budget_create'),
    path('budgets/<int:pk>/', views.budget_detail, name='budget_detail'),
    path('budgets/<int:pk>/update/', views.budget_update, name='budget_update'),
    path('budgets/<int:pk>/delete/', views.budget_delete, name='budget_delete'),
    
    # Счета (CRUD)
    path('invoices/', views.invoice_list, name='invoice_list'),
    path('invoices/create/', views.invoice_create, name='invoice_create'),
    path('invoices/<int:pk>/', views.invoice_detail, name='invoice_detail'),
    path('invoices/<int:pk>/update/', views.invoice_update, name='invoice_update'),
    path('invoices/<int:pk>/delete/', views.invoice_delete, name='invoice_delete'),
    
    # Платежи (CRUD)
    path('payments/', views.payment_list, name='payment_list'),
    path('payments/create/', views.payment_create, name='payment_create'),
    path('payments/<int:pk>/', views.payment_detail, name='payment_detail'),
    path('payments/<int:pk>/update/', views.payment_update, name='payment_update'),
    path('payments/<int:pk>/delete/', views.payment_delete, name='payment_delete'),
    
    # Расходы (CRUD)
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/create/', views.expense_create, name='expense_create'),
    path('expenses/<int:pk>/', views.expense_detail, name='expense_detail'),
    path('expenses/<int:pk>/update/', views.expense_update, name='expense_update'),
    path('expenses/<int:pk>/delete/', views.expense_delete, name='expense_delete'),
    
    # Документы КС (CRUD)
    path('ks-documents/', views.ks_document_list, name='ks_document_list'),
    path('ks-documents/create/', views.ks_document_create, name='ks_document_create'),
    path('ks-documents/<int:pk>/', views.ks_document_detail, name='ks_document_detail'),
    path('ks-documents/<int:pk>/update/', views.ks_document_update, name='ks_document_update'),
    path('ks-documents/<int:pk>/delete/', views.ks_document_delete, name='ks_document_delete'),
    path('ks-documents/<int:pk>/export-excel/', views.ks_document_export_excel, name='ks_document_export_excel'),
    
    # AJAX endpoints
    path('contract/<int:contract_id>/data/', views.get_contract_data, name='get_contract_data'),
    
    # Тестовый URL для проверки экспорта
    path('test-export/', views.test_export, name='test_export'),
    
    # Диагностическая страница
    path('debug-export/', views.debug_export, name='debug_export'),
] 