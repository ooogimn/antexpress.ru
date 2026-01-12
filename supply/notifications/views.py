from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone

from .models import (
    Notification, NotificationTemplate, NotificationRule, 
    UserNotificationSettings, ActivityLog
)
from .forms import (
    NotificationForm, NotificationTemplateForm, NotificationRuleForm, 
    UserNotificationSettingsForm, NotificationFilterForm
)


@login_required
def notification_list(request):
    """Список уведомлений"""
    form = NotificationFilterForm(request.GET)
    notification_list = Notification.objects.filter(recipient=request.user)
    
    if form.is_valid():
        if form.cleaned_data.get('notification_type'):
            notification_list = notification_list.filter(notification_type=form.cleaned_data['notification_type'])
        if form.cleaned_data.get('priority'):
            notification_list = notification_list.filter(priority=form.cleaned_data['priority'])
        if form.cleaned_data.get('is_read'):
            is_read = form.cleaned_data['is_read'] == 'True'
            notification_list = notification_list.filter(is_read=is_read)
        if form.cleaned_data.get('is_sent'):
            is_sent = form.cleaned_data['is_sent'] == 'True'
            notification_list = notification_list.filter(is_sent=is_sent)
        if form.cleaned_data.get('created_at_from'):
            notification_list = notification_list.filter(created_at__gte=form.cleaned_data['created_at_from'])
        if form.cleaned_data.get('created_at_to'):
            notification_list = notification_list.filter(created_at__lte=form.cleaned_data['created_at_to'])
        if form.cleaned_data.get('search'):
            search = form.cleaned_data['search']
            notification_list = notification_list.filter(
                Q(title__icontains=search) | Q(message__icontains=search)
            )
    
    notification_list = notification_list.order_by('-created_at')
    
    paginator = Paginator(notification_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'form': form,
        'title': 'Мои уведомления'
    }
    return render(request, 'supply/notifications/notification_list.html', context)


@login_required
def notification_detail(request, pk):
    """Детальная информация об уведомлении"""
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    
    # Отмечаем как прочитанное
    if not notification.is_read:
        notification.mark_as_read()
    
    context = {
        'notification': notification,
        'title': notification.title
    }
    return render(request, 'supply/notifications/notification_detail.html', context)


@login_required
def notification_create(request):
    """Создание уведомления (для администраторов)"""
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для создания уведомлений.')
        return redirect('supply:notifications:notification_list')
    
    if request.method == 'POST':
        form = NotificationForm(request.POST)
        if form.is_valid():
            notification = form.save()
            messages.success(request, 'Уведомление успешно создано.')
            return redirect('supply:notifications:notification_detail', pk=notification.pk)
    else:
        form = NotificationForm()
    
    context = {
        'form': form,
        'title': 'Создание уведомления'
    }
    return render(request, 'supply/notifications/notification_form.html', context)


@login_required
def notification_delete(request, pk):
    """Удаление уведомления"""
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    if request.method == 'POST':
        notification.delete()
        messages.success(request, 'Уведомление успешно удалено.')
        return redirect('supply:notifications:notification_list')
    
    context = {
        'notification': notification,
        'title': 'Удаление уведомления'
    }
    return render(request, 'supply/notifications/notification_confirm_delete.html', context)


@login_required
@require_http_methods(["POST"])
def notification_mark_read(request, pk):
    """Отметить уведомление как прочитанное"""
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notification.mark_as_read()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success'})
    
    messages.success(request, 'Уведомление отмечено как прочитанное.')
    return redirect('supply:notifications:notification_list')


@login_required
@require_http_methods(["POST"])
def notification_mark_all_read(request):
    """Отметить все уведомления как прочитанные"""
    count = Notification.objects.filter(recipient=request.user, is_read=False).update(
        is_read=True,
        read_at=timezone.now()
    )
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success', 'count': count})
    
    messages.success(request, f'Отмечено как прочитанные {count} уведомлений.')
    return redirect('supply:notifications:notification_list')


@login_required
def template_list(request):
    """Список шаблонов уведомлений"""
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для просмотра шаблонов.')
        return redirect('supply:notifications:notification_list')
    
    templates = NotificationTemplate.objects.order_by('name')
    
    context = {
        'templates': templates,
        'title': 'Шаблоны уведомлений'
    }
    return render(request, 'supply/notifications/template_list.html', context)


@login_required
def template_detail(request, pk):
    """Детальная информация о шаблоне"""
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для просмотра шаблонов.')
        return redirect('supply:notifications:notification_list')
    
    template = get_object_or_404(NotificationTemplate, pk=pk)
    
    context = {
        'template': template,
        'title': f'Шаблон {template.name}'
    }
    return render(request, 'supply/notifications/template_detail.html', context)


@login_required
def template_create(request):
    """Создание шаблона уведомления"""
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для создания шаблонов.')
        return redirect('supply:notifications:notification_list')
    
    if request.method == 'POST':
        form = NotificationTemplateForm(request.POST)
        if form.is_valid():
            template = form.save()
            messages.success(request, 'Шаблон успешно создан.')
            return redirect('supply:notifications:template_detail', pk=template.pk)
    else:
        form = NotificationTemplateForm()
    
    context = {
        'form': form,
        'title': 'Создание шаблона уведомления'
    }
    return render(request, 'supply/notifications/template_form.html', context)


@login_required
def template_edit(request, pk):
    """Редактирование шаблона уведомления"""
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для редактирования шаблонов.')
        return redirect('supply:notifications:notification_list')
    
    template = get_object_or_404(NotificationTemplate, pk=pk)
    if request.method == 'POST':
        form = NotificationTemplateForm(request.POST, instance=template)
        if form.is_valid():
            form.save()
            messages.success(request, 'Шаблон успешно обновлен.')
            return redirect('supply:notifications:template_detail', pk=template.pk)
    else:
        form = NotificationTemplateForm(instance=template)
    
    context = {
        'form': form,
        'template': template,
        'title': f'Редактирование шаблона {template.name}'
    }
    return render(request, 'supply/notifications/template_form.html', context)


@login_required
def template_delete(request, pk):
    """Удаление шаблона уведомления"""
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для удаления шаблонов.')
        return redirect('supply:notifications:notification_list')
    
    template = get_object_or_404(NotificationTemplate, pk=pk)
    if request.method == 'POST':
        template.delete()
        messages.success(request, 'Шаблон успешно удален.')
        return redirect('supply:notifications:template_list')
    
    context = {
        'template': template,
        'title': 'Удаление шаблона'
    }
    return render(request, 'supply/notifications/template_confirm_delete.html', context)


@login_required
def rule_list(request):
    """Список правил уведомлений"""
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для просмотра правил.')
        return redirect('supply:notifications:notification_list')
    
    rules = NotificationRule.objects.select_related('template').order_by('name')
    
    context = {
        'rules': rules,
        'title': 'Правила уведомлений'
    }
    return render(request, 'supply/notifications/rule_list.html', context)


@login_required
def rule_create(request):
    """Создание правила уведомления"""
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для создания правил.')
        return redirect('supply:notifications:notification_list')
    
    if request.method == 'POST':
        form = NotificationRuleForm(request.POST)
        if form.is_valid():
            rule = form.save()
            messages.success(request, 'Правило успешно создано.')
            return redirect('supply:notifications:rule_list')
    else:
        form = NotificationRuleForm()
    
    context = {
        'form': form,
        'title': 'Создание правила уведомления'
    }
    return render(request, 'supply/notifications/rule_form.html', context)


@login_required
def rule_edit(request, pk):
    """Редактирование правила уведомления"""
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для редактирования правил.')
        return redirect('supply:notifications:notification_list')
    
    rule = get_object_or_404(NotificationRule, pk=pk)
    if request.method == 'POST':
        form = NotificationRuleForm(request.POST, instance=rule)
        if form.is_valid():
            form.save()
            messages.success(request, 'Правило успешно обновлено.')
            return redirect('supply:notifications:rule_list')
    else:
        form = NotificationRuleForm(instance=rule)
    
    context = {
        'form': form,
        'rule': rule,
        'title': f'Редактирование правила {rule.name}'
    }
    return render(request, 'supply/notifications/rule_form.html', context)


@login_required
def rule_delete(request, pk):
    """Удаление правила уведомления"""
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для удаления правил.')
        return redirect('supply:notifications:notification_list')
    
    rule = get_object_or_404(NotificationRule, pk=pk)
    if request.method == 'POST':
        rule.delete()
        messages.success(request, 'Правило успешно удалено.')
        return redirect('supply:notifications:rule_list')
    
    context = {
        'rule': rule,
        'title': 'Удаление правила'
    }
    return render(request, 'supply/notifications/rule_confirm_delete.html', context)


@login_required
def user_settings(request):
    """Настройки уведомлений пользователя"""
    settings, created = UserNotificationSettings.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserNotificationSettingsForm(request.POST, instance=settings)
        if form.is_valid():
            form.save()
            messages.success(request, 'Настройки успешно сохранены.')
            return redirect('supply:notifications:user_settings')
    else:
        form = UserNotificationSettingsForm(instance=settings)
    
    context = {
        'form': form,
        'title': 'Настройки уведомлений'
    }
    return render(request, 'supply/notifications/user_settings.html', context)


# API endpoints
@login_required
@require_http_methods(["GET"])
def api_unread_count(request):
    """API: Количество непрочитанных уведомлений"""
    count = Notification.objects.filter(recipient=request.user, is_read=False).count()
    return JsonResponse({'count': count})


@login_required
@require_http_methods(["GET"])
def api_latest_notifications(request):
    """API: Последние уведомления"""
    limit = int(request.GET.get('limit', 5))
    notifications = Notification.objects.filter(recipient=request.user).order_by('-created_at')[:limit]
    
    data = [{
        'id': n.id,
        'title': n.title,
        'message': n.message,
        'notification_type': n.notification_type,
        'priority': n.priority,
        'is_read': n.is_read,
        'created_at': n.created_at.isoformat(),
    } for n in notifications]
    
    return JsonResponse({'notifications': data})


@login_required
def activity_log_list(request):
    """Список всех событий из журнала"""
    # Получаем параметры фильтрации
    event_type = request.GET.get('event_type', '')
    priority = request.GET.get('priority', '')
    user_id = request.GET.get('user', '')
    search = request.GET.get('search', '')
    
    # Базовый queryset
    activities = ActivityLog.objects.select_related('user', 'content_type').all()
    
    # Применяем фильтры
    if event_type:
        activities = activities.filter(event_type=event_type)
    
    if priority:
        activities = activities.filter(priority=priority)
    
    if user_id:
        activities = activities.filter(user_id=user_id)
    
    if search:
        activities = activities.filter(
            Q(title__icontains=search) | 
            Q(description__icontains=search) |
            Q(user__username__icontains=search)
        )
    
    # Пагинация
    paginator = Paginator(activities, 50)  # 50 записей на страницу
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Контекст для фильтров
    context = {
        'page_obj': page_obj,
        'event_types': ActivityLog.EVENT_TYPES,
        'priority_choices': ActivityLog.PRIORITY_CHOICES,
        'current_filters': {
            'event_type': event_type,
            'priority': priority,
            'user': user_id,
            'search': search,
        }
    }
    
    return render(request, 'supply/notifications/activity_log_list.html', context)


@login_required
def activity_log_detail(request, pk):
    """Детальная информация о событии"""
    try:
        activity = ActivityLog.objects.select_related('user', 'content_type').get(pk=pk)
        
        # Получаем связанный объект если есть
        related_object = None
        if activity.content_type and activity.object_id:
            try:
                related_object = activity.content_type.get_object_for_this_type(pk=activity.object_id)
            except:
                pass
        
        context = {
            'activity': activity,
            'related_object': related_object,
        }
        
        return render(request, 'supply/notifications/activity_log_detail.html', context)
        
    except ActivityLog.DoesNotExist:
        from django.http import Http404
        raise Http404("Событие не найдено")


@login_required
def recent_activities_api(request):
    """API для получения последних активностей (для главной панели)"""
    try:
        # Получаем 3 последних события
        recent_activities = ActivityLog.objects.select_related('user').order_by('-created_at')[:3]
        
        activities_data = []
        for activity in recent_activities:
            activities_data.append({
                'id': activity.id,
                'title': activity.title,
                'description': activity.description,
                'event_type': activity.get_event_type_display(),
                'priority': activity.priority,
                'user': activity.user.username if activity.user else 'Система',
                'time_ago': activity.get_time_ago(),
                'created_at': activity.created_at.strftime('%d.%m.%Y %H:%M'),
                'detail_url': f'/supply/notifications/activity/{activity.id}/'
            })
        
        return JsonResponse({
            'success': True,
            'activities': activities_data
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
