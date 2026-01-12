from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.db.models import Q
import json
from datetime import datetime, timedelta

from production.models import СМР, WorkOrder, MaterialRequest, MaterialConsumption, WorkProgress
from .models import TelegramUser, BotNotification, BotSession


@login_required
def bot_dashboard(request):
    """Дашборд для управления ботом"""
    # Статистика пользователей бота
    total_users = TelegramUser.objects.count()
    active_users = TelegramUser.objects.filter(is_active=True).count()
    new_users_today = TelegramUser.objects.filter(
        created_at__date=timezone.now().date()
    ).count()
    
    # Статистика уведомлений
    total_notifications = BotNotification.objects.count()
    sent_notifications = BotNotification.objects.filter(is_sent=True).count()
    pending_notifications = BotNotification.objects.filter(is_sent=False).count()
    
    # Последние активности
    recent_users = TelegramUser.objects.order_by('-last_activity')[:5]
    recent_notifications = BotNotification.objects.order_by('-created_at')[:5]
    
    context = {
        'total_users': total_users,
        'active_users': active_users,
        'new_users_today': new_users_today,
        'total_notifications': total_notifications,
        'sent_notifications': sent_notifications,
        'pending_notifications': pending_notifications,
        'recent_users': recent_users,
        'recent_notifications': recent_notifications,
    }
    
    return render(request, 'telegram_bot/dashboard.html', context)


@login_required
def bot_users(request):
    """Список пользователей бота"""
    users = TelegramUser.objects.all().order_by('-last_activity')
    
    # Фильтрация
    search = request.GET.get('search', '')
    if search:
        users = users.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search)
        )
    
    context = {
        'users': users,
        'search': search,
    }
    
    return render(request, 'telegram_bot/users.html', context)


@login_required
def bot_notifications(request):
    """Список уведомлений бота"""
    notifications = BotNotification.objects.select_related('user').order_by('-created_at')
    
    # Фильтрация
    notification_type = request.GET.get('type', '')
    if notification_type:
        notifications = notifications.filter(notification_type=notification_type)
    
    is_sent = request.GET.get('sent', '')
    if is_sent == 'true':
        notifications = notifications.filter(is_sent=True)
    elif is_sent == 'false':
        notifications = notifications.filter(is_sent=False)
    
    context = {
        'notifications': notifications,
        'notification_types': BotNotification.NOTIFICATION_TYPES,
        'selected_type': notification_type,
        'selected_sent': is_sent,
    }
    
    return render(request, 'telegram_bot/notifications.html', context)


@login_required
def bot_sessions(request):
    """Список сессий бота"""
    sessions = BotSession.objects.select_related('user').order_by('-last_activity')
    
    context = {
        'sessions': sessions,
    }
    
    return render(request, 'telegram_bot/sessions.html', context)


@login_required
def send_notification(request):
    """Отправка уведомления пользователям"""
    if request.method == 'POST':
        notification_type = request.POST.get('notification_type')
        title = request.POST.get('title')
        message = request.POST.get('message')
        user_ids = request.POST.getlist('user_ids')
        
        if not all([notification_type, title, message, user_ids]):
            return JsonResponse({'success': False, 'error': 'Не все поля заполнены'})
        
        # Создаем уведомления для выбранных пользователей
        notifications_created = 0
        for user_id in user_ids:
            try:
                user = TelegramUser.objects.get(id=user_id)
                BotNotification.objects.create(
                    user=user,
                    notification_type=notification_type,
                    title=title,
                    message=message,
                    related_object_type='manual'
                )
                notifications_created += 1
            except TelegramUser.DoesNotExist:
                continue
        
        return JsonResponse({
            'success': True, 
            'message': f'Создано {notifications_created} уведомлений'
        })
    
    # GET запрос - показываем форму
    users = TelegramUser.objects.filter(is_active=True).order_by('first_name', 'last_name')
    
    context = {
        'users': users,
        'notification_types': BotNotification.NOTIFICATION_TYPES,
    }
    
    return render(request, 'telegram_bot/send_notification.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def webhook(request):
    """Webhook для получения обновлений от Telegram"""
    try:
        data = json.loads(request.body)
        
        # Здесь должна быть логика обработки webhook
        # В реальном проекте нужно добавить проверку подписи
        
        return JsonResponse({'status': 'ok'})
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)


@login_required
def bot_settings(request):
    """Настройки бота"""
    if request.method == 'POST':
        # Обработка настроек
        pass
    
    context = {
        'bot_token': settings.TELEGRAM_BOT_TOKEN[:10] + '...' if settings.TELEGRAM_BOT_TOKEN else 'Не настроен',
        'webhook_url': settings.TELEGRAM_WEBHOOK_URL or 'Не настроен',
    }
    
    return render(request, 'telegram_bot/settings.html', context)


# API для получения данных
@login_required
def api_users(request):
    """API для получения списка пользователей"""
    users = TelegramUser.objects.filter(is_active=True).values(
        'id', 'user_id', 'username', 'first_name', 'last_name', 'last_activity'
    )
    return JsonResponse({'users': list(users)})


@login_required
def api_notifications_stats(request):
    """API для получения статистики уведомлений"""
    stats = {
        'total': BotNotification.objects.count(),
        'sent': BotNotification.objects.filter(is_sent=True).count(),
        'pending': BotNotification.objects.filter(is_sent=False).count(),
        'by_type': {}
    }
    
    for notification_type, _ in BotNotification.NOTIFICATION_TYPES:
        stats['by_type'][notification_type] = BotNotification.objects.filter(
            notification_type=notification_type
        ).count()
    
    return JsonResponse(stats)


@login_required
def api_recent_activity(request):
    """API для получения последней активности"""
    recent_notifications = BotNotification.objects.select_related('user').order_by('-created_at')[:10]
    recent_users = TelegramUser.objects.order_by('-last_activity')[:5]
    
    data = {
        'notifications': [
            {
                'id': n.id,
                'type': n.notification_type,
                'title': n.title,
                'user': f"{n.user.first_name} {n.user.last_name}",
                'created_at': n.created_at.isoformat(),
                'is_sent': n.is_sent
            }
            for n in recent_notifications
        ],
        'users': [
            {
                'id': u.id,
                'name': f"{u.first_name} {u.last_name}",
                'username': u.username,
                'last_activity': u.last_activity.isoformat()
            }
            for u in recent_users
        ]
    }
    
    return JsonResponse(data) 