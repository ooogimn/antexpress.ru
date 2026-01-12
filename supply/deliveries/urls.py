from django.urls import path
from . import views

app_name = 'deliveries'

urlpatterns = [
    # Доставки
    path('', views.delivery_list, name='delivery_list'),
    path('<int:pk>/', views.delivery_detail, name='delivery_detail'),
    path('create/', views.delivery_create, name='delivery_create'),
    path('<int:pk>/edit/', views.delivery_edit, name='delivery_edit'),
    path('<int:pk>/delete/', views.delivery_delete, name='delivery_delete'),
    
    # УПД
    path('upd/', views.upd_list, name='upd_list'),
    path('upd/<int:pk>/', views.upd_detail, name='upd_detail'),
    path('upd/create/', views.upd_create, name='upd_create'),
    path('upd/<int:pk>/edit/', views.upd_edit, name='upd_edit'),
]
