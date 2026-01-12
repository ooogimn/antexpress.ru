from django.urls import path
from . import views

app_name = 'invoices'

urlpatterns = [
    # Счета
    path('', views.invoice_list, name='invoice_list'),
    path('<int:pk>/', views.invoice_detail, name='invoice_detail'),
    path('create/', views.invoice_create, name='invoice_create'),
    path('<int:pk>/edit/', views.invoice_edit, name='invoice_edit'),
    path('<int:pk>/delete/', views.invoice_delete, name='invoice_delete'),
    
    # Платежи
    path('payments/', views.payment_list, name='payment_list'),
    path('payments/create/', views.payment_create, name='payment_create'),
    path('payments/<int:pk>/edit/', views.payment_edit, name='payment_edit'),
    
    # График платежей
    path('schedules/', views.payment_schedule_list, name='payment_schedule_list'),
    path('schedules/create/', views.payment_schedule_create, name='payment_schedule_create'),
]
