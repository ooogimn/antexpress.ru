from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from .views import main_dashboard

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', main_dashboard, name='home'),
    
    # Аутентификация
    path('auth/', include('authentication.urls')),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='admin/login.html'), name='admin_login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='admin_logout'),
    
    # Приложения
    path('supply/', include('supply.urls')),
    path('production/', include('production.urls')),
    path('participants/', include('participants.urls')),
    path('finance/', include('finance.urls')),
    path('pto/', include('pto.urls')),
    path('lawyers/', include('lawyers.urls')),
    path('bot/', include('telegram_bot.urls')),
    path('projects/', include('projects.urls')),
    path('blog/', include('blog.urls')),
    

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) 