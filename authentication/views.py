from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import get_random_string
from django.core.mail import send_mail
from django.conf import settings
import random
import string
from .models import User, UserProfile, AccessControl, DocumentAccess, AuthSession, VerificationCode
from .forms import (
    CustomUserCreationForm, PhoneLoginForm, TelegramLoginForm, YandexLoginForm,
    CustomAuthenticationForm, VerificationCodeForm, UserProfileForm, 
    PasswordChangeForm, AuthMethodForm
)


def auth_method_choice(request):
    """Выбор способа аутентификации"""
    if request.method == 'POST':
        form = AuthMethodForm(request.POST)
        if form.is_valid():
            auth_method = form.cleaned_data['auth_method']
            if auth_method == 'username':
                return redirect('authentication:login')
            elif auth_method == 'phone':
                return redirect('authentication:phone_login')
            elif auth_method == 'telegram':
                return redirect('authentication:telegram_login')
            elif auth_method == 'yandex':
                return redirect('authentication:yandex_login')
    else:
        form = AuthMethodForm()
    
    context = {
        'form': form,
        'title': 'Выбор способа входа'
    }
    return render(request, 'authentication/auth_method_choice.html', context)


def register(request):
    """Регистрация нового пользователя"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.save()
            
            # Создаем профиль пользователя
            UserProfile.objects.create(user=user)
            
            # Отправляем коды верификации для указанных способов
            if user.phone:
                send_verification_code(user, 'phone', user.phone)
            if user.yandex_email:
                send_verification_code(user, 'yandex', user.yandex_email)
            
            messages.success(request, 'Регистрация успешна! Подтвердите указанные способы аутентификации.')
            return redirect('authentication:verification', user_id=user.id)
    else:
        form = CustomUserCreationForm()
    
    context = {
        'form': form,
        'title': 'Регистрация'
    }
    return render(request, 'authentication/register.html', context)


def login_view(request):
    """Вход по логину и паролю"""
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            
            # Создаем сессию аутентификации
            create_auth_session(request, user, 'username')
            
            messages.success(request, f'Добро пожаловать, {user.get_full_name()}!')
            return redirect('home')
    else:
        form = CustomAuthenticationForm()
    
    context = {
        'form': form,
        'title': 'Вход в систему'
    }
    return render(request, 'authentication/login.html', context)


def phone_login(request):
    """Вход по телефону"""
    if request.method == 'POST':
        form = PhoneLoginForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data['phone']
            verification_code = form.cleaned_data['verification_code']
            
            try:
                user = User.objects.get(phone=phone, is_phone_verified=True)
                verification = VerificationCode.objects.get(
                    user=user,
                    verification_type='phone',
                    code=verification_code,
                    is_used=False,
                    is_expired=False
                )
                
                # Отмечаем код как использованный
                verification.is_used = True
                verification.used_at = timezone.now()
                verification.save()
                
                login(request, user)
                create_auth_session(request, user, 'phone')
                
                messages.success(request, f'Добро пожаловать, {user.get_full_name()}!')
                return redirect('home')
                
            except (User.DoesNotExist, VerificationCode.DoesNotExist):
                messages.error(request, 'Неверный код подтверждения')
    else:
        form = PhoneLoginForm()
    
    context = {
        'form': form,
        'title': 'Вход по телефону'
    }
    return render(request, 'authentication/phone_login.html', context)


def telegram_login(request):
    """Вход через Telegram"""
    if request.method == 'POST':
        form = TelegramLoginForm(request.POST)
        if form.is_valid():
            telegram_id = form.cleaned_data['telegram_id']
            
            try:
                user = User.objects.get(telegram_id=telegram_id, is_telegram_verified=True)
                login(request, user)
                create_auth_session(request, user, 'telegram')
                
                messages.success(request, f'Добро пожаловать, {user.get_full_name()}!')
                return redirect('home')
                
            except User.DoesNotExist:
                messages.error(request, 'Пользователь с таким Telegram ID не найден')
    else:
        form = TelegramLoginForm()
    
    context = {
        'form': form,
        'title': 'Вход через Telegram'
    }
    return render(request, 'authentication/telegram_login.html', context)


def yandex_login(request):
    """Вход через Яндекс"""
    if request.method == 'POST':
        form = YandexLoginForm(request.POST)
        if form.is_valid():
            yandex_email = form.cleaned_data['yandex_email']
            verification_code = form.cleaned_data['verification_code']
            
            try:
                user = User.objects.get(yandex_email=yandex_email, is_yandex_verified=True)
                verification = VerificationCode.objects.get(
                    user=user,
                    verification_type='yandex',
                    code=verification_code,
                    is_used=False,
                    is_expired=False
                )
                
                # Отмечаем код как использованный
                verification.is_used = True
                verification.used_at = timezone.now()
                verification.save()
                
                login(request, user)
                create_auth_session(request, user, 'yandex')
                
                messages.success(request, f'Добро пожаловать, {user.get_full_name()}!')
                return redirect('home')
                
            except (User.DoesNotExist, VerificationCode.DoesNotExist):
                messages.error(request, 'Неверный код подтверждения')
    else:
        form = YandexLoginForm()
    
    context = {
        'form': form,
        'title': 'Вход через Яндекс'
    }
    return render(request, 'authentication/yandex_login.html', context)


def verification(request, user_id):
    """Ввод кода верификации"""
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        form = VerificationCodeForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code']
            
            try:
                verification = VerificationCode.objects.get(
                    user=user,
                    code=code,
                    is_used=False,
                    is_expired=False
                )
                
                # Отмечаем код как использованный
                verification.is_used = True
                verification.used_at = timezone.now()
                verification.save()
                
                # Обновляем статус верификации пользователя
                if verification.verification_type == 'phone':
                    user.is_phone_verified = True
                elif verification.verification_type == 'yandex':
                    user.is_yandex_verified = True
                
                user.save()
                
                messages.success(request, f'{verification.get_verification_type_display()} успешно подтвержден!')
                
                # Автоматически входим в систему после верификации
                login(request, user)
                create_auth_session(request, user, verification.verification_type)
                
                messages.success(request, f'Добро пожаловать, {user.get_full_name()}!')
                return redirect('home')
                
            except VerificationCode.DoesNotExist:
                messages.error(request, 'Неверный код подтверждения')
    else:
        form = VerificationCodeForm()
    
    context = {
        'form': form,
        'user': user,
        'verification_type': 'телефон' if user.phone else 'email',
        'title': 'Подтверждение кода'
    }
    return render(request, 'authentication/verification.html', context)


def send_verification_code(request, user_id, verification_type):
    """Отправка кода верификации"""
    user = get_object_or_404(User, id=user_id)
    
    if verification_type == 'phone' and user.phone:
        send_verification_code(user, 'phone', user.phone)
        messages.success(request, f'Код подтверждения отправлен на номер {user.phone}')
    elif verification_type == 'yandex' and user.yandex_email:
        send_verification_code(user, 'yandex', user.yandex_email)
        messages.success(request, f'Код подтверждения отправлен на email {user.yandex_email}')
    
    return redirect('authentication:verification', user_id=user.id)


def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.success(request, 'Вы успешно вышли из системы')
    return redirect('home')


@login_required
def profile(request):
    """Профиль пользователя"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлен!')
            return redirect('authentication:profile')
    else:
        form = UserProfileForm(instance=profile)
    
    # Заявки в работе (где пользователь - исполнитель)
    try:
        from supply.requests.models import SupplyRequest
        
        # Заявки в работе у данного пользователя
        requests_in_work = SupplyRequest.objects.filter(
            started_by=request.user,
            status='in_progress'
        ).select_related('requester', 'contractor').order_by('-started_at')[:5]
        
        # Заявки, созданные пользователем  
        my_created_requests = SupplyRequest.objects.filter(
            created_by=request.user
        ).select_related('started_by', 'approved_by').order_by('-created_at')[:5]
        
        # Статистика заявок
        my_requests_stats = {
            'in_work_count': SupplyRequest.objects.filter(
                started_by=request.user,
                status='in_progress'
            ).count(),
            'created_count': SupplyRequest.objects.filter(
                created_by=request.user
            ).count(),
            'approved_count': SupplyRequest.objects.filter(
                created_by=request.user,
                status__in=['approved', 'in_progress', 'completed']
            ).count(),
            'completed_work_count': SupplyRequest.objects.filter(
                started_by=request.user,
                status='completed'
            ).count(),
        }
    except ImportError:
        # Если модуль supply не доступен
        requests_in_work = []
        my_created_requests = []
        my_requests_stats = {}
    
    context = {
        'form': form,
        'title': 'Профиль пользователя',
        'requests_in_work': requests_in_work,
        'my_created_requests': my_created_requests,
        'my_requests_stats': my_requests_stats,
    }
    return render(request, 'authentication/profile.html', context)


@login_required
def change_password(request):
    """Смена пароля"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Пароль успешно изменен!')
            return redirect('authentication:profile')
    else:
        form = PasswordChangeForm(request.user)
    
    context = {
        'form': form,
        'title': 'Смена пароля'
    }
    return render(request, 'authentication/change_password.html', context)


def send_verification_code(user, verification_type, target):
    """Отправка кода верификации пользователю"""
    # Генерируем код
    code = ''.join(random.choices(string.digits, k=6))
    
    # Создаем запись о коде
    verification = VerificationCode.objects.create(
        user=user,
        verification_type=verification_type,
        code=code,
        target=target,
        expires_at=timezone.now() + timezone.timedelta(minutes=10)
    )
    
    # Отправляем код в зависимости от типа
    if verification_type == 'phone':
        # Здесь должна быть интеграция с SMS-сервисом
        print(f"SMS код {code} отправлен на {target}")
    elif verification_type == 'yandex':
        send_yandex_verification_email(target, code)
    
    return verification


def send_yandex_verification_email(email, code):
    """Отправка кода верификации на Яндекс почту"""
    subject = 'Код подтверждения для входа в систему'
    message = f'''
    Здравствуйте!
    
    Ваш код подтверждения для входа в систему: {code}
    
    Код действителен в течение 10 минут.
    
    Если вы не запрашивали этот код, проигнорируйте это письмо.
    
    С уважением,
    Команда поддержки
    '''
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Ошибка отправки email: {e}")


def create_auth_session(request, user, auth_method):
    """Создание сессии аутентификации"""
    AuthSession.objects.create(
        user=user,
        auth_method=auth_method,
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', ''),
        device_info=get_device_info(request)
    )


def get_client_ip(request):
    """Получение IP адреса клиента"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_device_info(request):
    """Получение информации об устройстве"""
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    if 'Mobile' in user_agent:
        return 'Мобильное устройство'
    elif 'Tablet' in user_agent:
        return 'Планшет'
    else:
        return 'Компьютер'
