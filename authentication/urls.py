from django.urls import path
from . import views

app_name = 'authentication'

urlpatterns = [
    # Основные страницы аутентификации
    path('', views.auth_method_choice, name='auth_method_choice'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Способы входа
    path('phone-login/', views.phone_login, name='phone_login'),
    path('telegram-login/', views.telegram_login, name='telegram_login'),
    path('yandex-login/', views.yandex_login, name='yandex_login'),
    
    # Верификация
    path('verification/<int:user_id>/<str:verification_type>/', views.verification, name='verification'),
    path('send-verification-code/<int:user_id>/<str:verification_type>/', views.send_verification_code, name='send_verification_code'),
    
    # Профиль
    path('profile/', views.profile, name='profile'),
    path('change-password/', views.change_password, name='change_password'),
] 