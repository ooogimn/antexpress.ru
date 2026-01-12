from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.http import JsonResponse
from django.db.models import Q, Sum, Count
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from .models import SupplyRequest, SupplyRequestItem, RequestApproval
from .forms import (
    SupplyRequestForm, SupplyRequestEditForm, SupplyRequestItemForm, RequestApprovalForm, 
    SupplyRequestFilterForm
)

# Импорты для PDF экспорта
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

def setup_cyrillic_fonts():
    """Настройка шрифтов с поддержкой кириллицы для ReportLab"""
    # Список шрифтов для попытки регистрации (в порядке приоритета)
    font_candidates = [
        'STSong-Light',      # Лучший выбор для кириллицы
        'HeiseiMin-W3',      # Альтернативный
        'HYSong',            # Резервный
        'DejaVuSans'         # Крайний случай
    ]
    
    registered_font = None
    
    # Пытаемся зарегистрировать один из шрифтов
    for font_name in font_candidates:
        try:
            pdfmetrics.registerFont(UnicodeCIDFont(font_name))
            registered_font = font_name
            print(f"DEBUG: Успешно зарегистрирован шрифт {font_name}")
            break
        except Exception as e:
            print(f"DEBUG: Не удалось зарегистрировать {font_name}: {e}")
            continue
    
    # Если ни один шрифт не зарегистрирован, используем стандартный
    if not registered_font:
        print("DEBUG: Используем стандартный шрифт Helvetica")
        return 'Helvetica'
    
    # Настраиваем маппинг для всех стандартных шрифтов
    try:
        addMapping('Helvetica', 0, registered_font)
        addMapping('Helvetica', 1, registered_font)
        addMapping('Helvetica-Bold', 0, registered_font)
        addMapping('Helvetica-Bold', 1, registered_font)
        addMapping('Times-Roman', 0, registered_font)
        addMapping('Times-Bold', 0, registered_font)
        addMapping('Times-Italic', 0, registered_font)
        addMapping('Times-BoldItalic', 0, registered_font)
        addMapping('Courier', 0, registered_font)
        addMapping('Courier-Bold', 0, registered_font)
        addMapping('Courier-Oblique', 0, registered_font)
        addMapping('Courier-BoldOblique', 0, registered_font)
        
        print(f"DEBUG: Настроен маппинг для шрифта {registered_font}")
    except Exception as e:
        print(f"DEBUG: Ошибка при настройке маппинга: {e}")
    
    return registered_font


def create_pdf_document(file_path, pagesize, title=""):
    """Создает PDF документ с поддержкой кириллицы"""
    from reportlab.platypus import SimpleDocTemplate
    
    # Настраиваем шрифты с поддержкой кириллицы
    cyrillic_font = setup_cyrillic_fonts()
    
    # Создаем документ с поддержкой кириллицы
    doc = SimpleDocTemplate(
        file_path, 
        pagesize=pagesize, 
        encoding='utf-8',
        title=title
    )
    
    print(f"DEBUG: Создан PDF документ с шрифтом {cyrillic_font}")
    return doc

def create_cyrillic_style(base_style, font_name=None, font_size=10, encoding='utf-8'):
    """Создает стиль с поддержкой кириллицы"""
    from reportlab.lib.styles import ParagraphStyle
    
    # Если шрифт не указан, используем настроенный кириллический шрифт
    if font_name is None:
        font_name = setup_cyrillic_fonts()
    
    # Создаем уникальное имя для стиля
    style_name = f'Custom{base_style.__class__.__name__}_{font_name}_{font_size}'
    
    return ParagraphStyle(
        style_name,
        parent=base_style,
        fontName=font_name,
        fontSize=font_size,
        encoding=encoding
    )


def test_cyrillic_support():
    """Тестирует поддержку кириллицы в текущем шрифте"""
    try:
        cyrillic_font = setup_cyrillic_fonts()
        test_text = "Тест кириллицы: АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
        
        print(f"DEBUG: Текущий шрифт: {cyrillic_font}")
        print(f"DEBUG: Тестовый текст: {test_text}")
        
        return cyrillic_font
    except Exception as e:
        print(f"DEBUG: Ошибка при тестировании кириллицы: {e}")
        return 'Helvetica'


@login_required
def request_list(request):
    """Список заявок на поставку"""
    from django.db.models import Count, CharField, Value
    from django.db.models.functions import Concat, Coalesce
    
    form = SupplyRequestFilterForm(request.GET)
    request_list = SupplyRequest.objects.select_related('requester', 'contractor').prefetch_related('items__tmc__subcategory__category')
    
    # Добавляем аннотации для подсчета позиций
    request_list = request_list.annotate(
        items_count=Count('items', distinct=True)
    )
    
    if form.is_valid():
        if form.cleaned_data.get('priority'):
            request_list = request_list.filter(priority=form.cleaned_data['priority'])
        if form.cleaned_data.get('status'):
            request_list = request_list.filter(status=form.cleaned_data['status'])
        if form.cleaned_data.get('category'):
            request_list = request_list.filter(items__tmc__subcategory__category=form.cleaned_data['category'])
        if form.cleaned_data.get('subcategory'):
            request_list = request_list.filter(items__tmc__subcategory=form.cleaned_data['subcategory'])
        if form.cleaned_data.get('requested_date_from'):
            request_list = request_list.filter(requested_date__gte=form.cleaned_data['requested_date_from'])
        if form.cleaned_data.get('requested_date_to'):
            request_list = request_list.filter(requested_date__lte=form.cleaned_data['requested_date_to'])
        if form.cleaned_data.get('required_date_from'):
            request_list = request_list.filter(required_date__gte=form.cleaned_data['required_date_from'])
        if form.cleaned_data.get('required_date_to'):
            request_list = request_list.filter(required_date__lte=form.cleaned_data['required_date_to'])
        if form.cleaned_data.get('search'):
            search = form.cleaned_data['search']
            request_list = request_list.filter(
                Q(number__icontains=search) | 
                Q(title__icontains=search) |
                Q(requester__last_name__icontains=search) |
                Q(requester__first_name__icontains=search)
            )
    
    # Применяем сортировку
    ordering = form.cleaned_data.get('ordering', '-created_at') if form.is_valid() else '-created_at'
    if ordering:
        request_list = request_list.order_by(ordering, '-created_at').distinct()
    else:
        # Сортировка по умолчанию - по новизне (самые новые сначала)
        request_list = request_list.order_by('-created_at', '-requested_date').distinct()
    
    paginator = Paginator(request_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'form': form,
        'title': 'Список заявок на поставку'
    }
    return render(request, 'supply/requests/request_list.html', context)


@login_required
def request_detail(request, pk):
    """Детальная информация о заявке"""
    from django.db.models import Sum, Avg, Count
    
    supply_request = get_object_or_404(SupplyRequest, pk=pk)
    items = supply_request.items.select_related('tmc').prefetch_related('documents').all()
    approvals = supply_request.approvals.all()
    
    # Проверяем права редактирования
    can_edit = supply_request.can_edit(request.user)
    
    # Статистика
    items_stats = items.aggregate(
        total_quantity=Sum('quantity'),
        avg_price=Avg('estimated_price'),
        items_count=Count('id'),
        total_amount=Sum('total_amount')
    )
    
    context = {
        'object': supply_request,  # Изменено для совместимости с шаблоном
        'supply_request': supply_request,
        'items': items,
        'approvals': approvals,
        'items_stats': items_stats,
        'total_items': items_stats['items_count'],
        'total_amount': items_stats['total_amount'] or 0,
        'can_edit': can_edit,
        'title': f'Заявка: {supply_request.number}'
    }
    return render(request, 'supply/requests/request_detail.html', context)


@login_required
def request_create(request):
    """Создание новой заявки"""
    if request.method == 'POST':
        form = SupplyRequestForm(request.POST)
        if form.is_valid():
            supply_request = form.save(commit=False)
            supply_request.created_by = request.user
            # Убеждаемся, что статус - черновик при создании
            supply_request.status = 'draft'
            supply_request.save()
            
            # Обработка новых позиций ТМЦ
            new_items_data = {}

            for key, value in request.POST.items():
                if key.startswith('new_items['):
                    # Парсим ключи типа new_items[new_0][tmc_id]
                    parts = key.split('[')
                    if len(parts) >= 3:
                        item_id = parts[1].rstrip(']')
                        field_name = parts[2].rstrip(']')
                        
                        if item_id not in new_items_data:
                            new_items_data[item_id] = {}
                        new_items_data[item_id][field_name] = value
            
            # Создание позиций заявки
            from supply.core.models import TMC
            for item_id, item_data in new_items_data.items():
                if all(key in item_data for key in ['tmc_id', 'quantity', 'estimated_price']):
                    try:
                        tmc = TMC.objects.get(id=item_data['tmc_id'])
                        SupplyRequestItem.objects.create(
                            request=supply_request,
                            tmc=tmc,
                            quantity=item_data['quantity'],
                            estimated_price=item_data['estimated_price'],
                            notes=item_data.get('notes', '')
                        )
                    except TMC.DoesNotExist:
                        messages.warning(request, f'ТМЦ с ID {item_data["tmc_id"]} не найден.')
            
            messages.success(request, 'Заявка успешно создана.')
            return redirect('supply:requests:request_detail', pk=supply_request.pk)
        else:
            # Добавим отладочное сообщение для ошибок формы
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = SupplyRequestForm()
    
    context = {
        'form': form,
        'title': 'Создание заявки на поставку'
    }
    return render(request, 'supply/requests/request_form.html', context)


@login_required
def request_edit(request, pk):
    """Редактирование заявки"""
    supply_request = get_object_or_404(SupplyRequest, pk=pk)
    if request.method == 'POST':
        form = SupplyRequestEditForm(request.POST, instance=supply_request)
        if form.is_valid():
            form.save()
            
            # Обработка новых позиций ТМЦ (аналогично созданию)
            new_items_data = {}

            for key, value in request.POST.items():
                if key.startswith('new_items['):
                    # Парсим ключи типа new_items[new_0][tmc_id]
                    parts = key.split('[')
                    if len(parts) >= 3:
                        item_id = parts[1].rstrip(']')
                        field_name = parts[2].rstrip(']')
                        
                        if item_id not in new_items_data:
                            new_items_data[item_id] = {}
                        new_items_data[item_id][field_name] = value
            
            # Создание новых позиций заявки
            from supply.core.models import TMC
            for item_id, item_data in new_items_data.items():
                if all(key in item_data for key in ['tmc_id', 'quantity', 'estimated_price']):
                    try:
                        tmc = TMC.objects.get(id=item_data['tmc_id'])
                        SupplyRequestItem.objects.create(
                            request=supply_request,
                            tmc=tmc,
                            quantity=item_data['quantity'],
                            estimated_price=item_data['estimated_price'],
                            notes=item_data.get('notes', '')
                        )
                    except TMC.DoesNotExist:
                        messages.warning(request, f'ТМЦ с ID {item_data["tmc_id"]} не найден.')
            
            messages.success(request, 'Заявка успешно обновлена.')
            return redirect('supply:requests:request_detail', pk=supply_request.pk)
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = SupplyRequestEditForm(instance=supply_request)
    
    # Получаем существующие позиции заявки
    existing_items = supply_request.items.select_related('tmc').all()
    
    context = {
        'form': form,
        'supply_request': supply_request,
        'existing_items': existing_items,
        'title': f'Редактирование заявки: {supply_request.number}'
    }
    return render(request, 'supply/requests/request_form.html', context)


@login_required
def request_delete(request, pk):
    """Удаление заявки"""
    supply_request = get_object_or_404(SupplyRequest, pk=pk)
    
    # Проверка прав доступа: только создатель заявки или администратор могут удалить
    if supply_request.created_by != request.user and not request.user.is_staff:
        messages.error(request, 'У вас нет прав для удаления этой заявки.')
        return redirect('supply:requests:request_detail', pk=pk)
    
    # Проверка статуса: нельзя удалять утвержденные или выполненные заявки
    if supply_request.status in ['approved', 'in_progress', 'completed']:
        messages.error(request, 'Нельзя удалить заявку в статусе "{}".'.format(supply_request.get_status_display()))
        return redirect('supply:requests:request_detail', pk=pk)
    
    if request.method == 'POST':
        supply_request.delete()
        messages.success(request, 'Заявка успешно удалена.')
        return redirect('supply:requests:request_list')
    
    context = {
        'object': supply_request,
        'supply_request': supply_request,
        'title': f'Удаление заявки: {supply_request.number}'
    }
    return render(request, 'supply/requests/request_confirm_delete.html', context)


@login_required
def request_submit(request, pk):
    """Подача заявки на рассмотрение"""
    supply_request = get_object_or_404(SupplyRequest, pk=pk)
    if request.method == 'POST':
        supply_request.status = 'submitted'
        supply_request.save()
        messages.success(request, 'Заявка успешно подана на рассмотрение.')
        return redirect('supply:requests:request_detail', pk=supply_request.pk)
    
    context = {
        'supply_request': supply_request,
        'title': f'Подача заявки: {supply_request.number}'
    }
    return render(request, 'supply/requests/request_submit.html', context)


@login_required
def request_approve(request, pk):
    """Утверждение заявки"""
    supply_request = get_object_or_404(SupplyRequest, pk=pk)
    if request.method == 'POST':
        supply_request.status = 'approved'
        supply_request.approved_by = request.user
        supply_request.approved_at = timezone.now()
        supply_request.save()
        
        # Создаем запись об утверждении
        RequestApproval.objects.create(
            request=supply_request,
            approver=request.user,
            approved=True
        )
        
        messages.success(request, 'Заявка успешно утверждена.')
        return redirect('supply:requests:request_detail', pk=supply_request.pk)
    
    context = {
        'supply_request': supply_request,
        'title': f'Утверждение заявки: {supply_request.number}'
    }
    return render(request, 'supply/requests/request_approve.html', context)


@login_required
def request_reject(request, pk):
    """Отклонение заявки"""
    supply_request = get_object_or_404(SupplyRequest, pk=pk)
    if request.method == 'POST':
        supply_request.status = 'cancelled'
        supply_request.save()
        
        # Создаем запись об отклонении
        RequestApproval.objects.create(
            request=supply_request,
            approver=request.user,
            approved=False
        )
        
        messages.success(request, 'Заявка отклонена.')
        return redirect('supply:requests:request_detail', pk=supply_request.pk)
    
    context = {
        'supply_request': supply_request,
        'title': f'Отклонение заявки: {supply_request.number}'
    }
    return render(request, 'supply/requests/request_reject.html', context)


@login_required
def request_start_work(request, pk):
    """Взять заявку в работу"""
    supply_request = get_object_or_404(SupplyRequest, pk=pk)
    
    # Проверка статуса
    if supply_request.status != 'approved':
        messages.error(request, 'Только утвержденные заявки можно взять в работу.')
        return redirect('supply:requests:request_detail', pk=pk)
    
    if request.method == 'POST':
        # Изменяем статус заявки
        supply_request.status = 'in_progress'
        supply_request.started_by = request.user
        supply_request.started_at = timezone.now()
        supply_request.save()
        
        messages.success(request, 'Заявка успешно взята в работу.')
        return redirect('supply:requests:request_detail', pk=supply_request.pk)
    
    context = {
        'supply_request': supply_request,
        'title': f'Взятие в работу заявки: {supply_request.number}'
    }
    return render(request, 'supply/requests/request_start_work.html', context)


@login_required
def request_item_create(request, request_pk):
    """Создание позиции заявки"""
    supply_request = get_object_or_404(SupplyRequest, pk=request_pk)
    if request.method == 'POST':
        form = SupplyRequestItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.request = supply_request
            item.save()
            messages.success(request, 'Позиция заявки успешно добавлена.')
            return redirect('supply:requests:request_detail', pk=supply_request.pk)
    else:
        form = SupplyRequestItemForm()
    
    context = {
        'form': form,
        'supply_request': supply_request,
        'title': 'Добавление позиции в заявку'
    }
    return render(request, 'supply/requests/request_item_form.html', context)


@login_required
def request_item_edit(request, pk):
    """Редактирование позиции заявки"""
    item = get_object_or_404(SupplyRequestItem, pk=pk)
    if request.method == 'POST':
        form = SupplyRequestItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Позиция заявки успешно обновлена.')
            return redirect('supply:requests:request_detail', pk=item.request.pk)
    else:
        form = SupplyRequestItemForm(instance=item)
    
    context = {
        'form': form,
        'item': item,
        'supply_request': item.request,
        'title': 'Редактирование позиции заявки'
    }
    return render(request, 'supply/requests/request_item_form.html', context)


@login_required
def request_item_delete(request, pk):
    """Удаление позиции заявки"""
    item = get_object_or_404(SupplyRequestItem, pk=pk)
    supply_request = item.request
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Позиция заявки успешно удалена.')
        return redirect('supply:requests:request_detail', pk=supply_request.pk)
    
    context = {
        'item': item,
        'supply_request': supply_request,
        'title': 'Удаление позиции заявки'
    }
    return render(request, 'supply/requests/request_item_confirm_delete.html', context)


@login_required
def my_requests(request):
    """Мои заявки"""
    my_requests_list = SupplyRequest.objects.filter(created_by=request.user)
    
    # Фильтрация
    status = request.GET.get('status')
    if status:
        my_requests_list = my_requests_list.filter(status=status)
    
    priority = request.GET.get('priority')
    if priority:
        my_requests_list = my_requests_list.filter(priority=priority)
    
    search = request.GET.get('search')
    if search:
        my_requests_list = my_requests_list.filter(
            Q(number__icontains=search) | Q(title__icontains=search)
        )
    
    paginator = Paginator(my_requests_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Мои заявки'
    }
    return render(request, 'supply/requests/my_requests.html', context)


@login_required
def pending_approvals(request):
    """Заявки, ожидающие утверждения"""
    pending_requests = SupplyRequest.objects.filter(status='submitted')
    
    # Фильтрация
    priority = request.GET.get('priority')
    if priority:
        pending_requests = pending_requests.filter(priority=priority)
    
    requester = request.GET.get('requester')
    if requester:
        pending_requests = pending_requests.filter(requester=requester)
    
    search = request.GET.get('search')
    if search:
        pending_requests = pending_requests.filter(
            Q(number__icontains=search) | Q(title__icontains=search)
        )
    
    paginator = Paginator(pending_requests, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Заявки на утверждение'
    }
    return render(request, 'supply/requests/pending_approvals.html', context)


# API endpoints
@login_required
@require_http_methods(["GET"])
def api_request_status(request):
    """API для получения статуса заявки"""
    request_id = request.GET.get('request_id')
    if request_id:
        try:
            supply_request = SupplyRequest.objects.get(id=request_id)
            data = {
                'id': supply_request.id,
                'number': supply_request.number,
                'status': supply_request.status,
                'priority': supply_request.priority,
                'total_amount': float(supply_request.total_amount),
            }
            return JsonResponse(data)
        except SupplyRequest.DoesNotExist:
            return JsonResponse({'error': 'Заявка не найдена'}, status=404)
    return JsonResponse({'error': 'Не указан ID заявки'}, status=400)


@login_required
def request_export_excel(request, pk):
    """Экспорт заявки в Excel"""
    from django.http import HttpResponse
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter
    from datetime import datetime
    import os
    from django.conf import settings
    
    supply_request = get_object_or_404(SupplyRequest, pk=pk)
    
    # Создаем новую книгу Excel
    wb = Workbook()
    ws = wb.active
    ws.title = f"Заявка {supply_request.number}"
    
    # Стили для заголовков
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    
    # Стили для границ
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Заголовок документа
    ws.merge_cells('A1:F1')
    ws['A1'] = f"ЗАЯВКА НА ПОСТАВКУ № {supply_request.number}"
    ws['A1'].font = Font(bold=True, size=16)
    ws['A1'].alignment = Alignment(horizontal="center")
    
    # Основная информация о заявке
    row = 3
    ws[f'A{row}'] = "Основная информация"
    ws[f'A{row}'].font = Font(bold=True, size=14)
    ws.merge_cells(f'A{row}:F{row}')
    row += 1
    
    # Информация о заявке
    info_data = [
        ("Номер заявки:", supply_request.number),
        ("Название:", supply_request.title),
        ("Приоритет:", supply_request.get_priority_display()),
        ("Статус:", supply_request.get_status_display()),
        ("Заявитель:", f"{supply_request.requester.last_name} {supply_request.requester.first_name}"),
        ("Поставщик:", supply_request.contractor.name if supply_request.contractor else "Не указан"),
        ("Дата заявки:", supply_request.requested_date.strftime("%d.%m.%Y") if supply_request.requested_date else ""),
        ("Требуемая дата:", supply_request.required_date.strftime("%d.%m.%Y") if supply_request.required_date else ""),
        ("Создана:", supply_request.created_at.strftime("%d.%m.%Y %H:%M") if supply_request.created_at else ""),
        ("Сумма заявки:", f"{supply_request.total_amount} ₽" if supply_request.total_amount else "0 ₽"),
    ]
    
    for label, value in info_data:
        ws[f'A{row}'] = label
        ws[f'B{row}'] = value
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'A{row}'].border = thin_border
        ws[f'B{row}'].border = thin_border
        row += 1
    
    if supply_request.description:
        row += 1
        ws[f'A{row}'] = "Описание:"
        ws[f'A{row}'].font = Font(bold=True)
        ws.merge_cells(f'B{row}:F{row}')
        ws[f'B{row}'] = supply_request.description
        row += 1
    
    if supply_request.notes:
        row += 1
        ws[f'A{row}'] = "Примечания:"
        ws[f'A{row}'].font = Font(bold=True)
        ws.merge_cells(f'B{row}:F{row}')
        ws[f'B{row}'] = supply_request.notes
        row += 1
    
    # Позиции заявки
    row += 2
    ws[f'A{row}'] = "Позиции заявки"
    ws[f'A{row}'].font = Font(bold=True, size=14)
    ws.merge_cells(f'A{row}:F{row}')
    row += 1
    
    # Заголовки таблицы позиций
    headers = ["№", "Код ТМЦ", "Наименование ТМЦ", "Количество", "Ед. изм.", "Ориент. цена", "Сумма", "Примечания"]
    for col, header in enumerate(headers, 1):
        cell = ws[f'{get_column_letter(col)}{row}']
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    row += 1
    
    # Данные позиций
    for i, item in enumerate(supply_request.items.all(), 1):
        ws[f'A{row}'] = i
        ws[f'B{row}'] = item.tmc.code if item.tmc.code else ""
        ws[f'C{row}'] = item.tmc.name if item.tmc.name else ""
        ws[f'D{row}'] = item.quantity
        ws[f'E{row}'] = item.tmc.unit if item.tmc.unit else ""
        ws[f'F{row}'] = item.estimated_price if item.estimated_price else 0
        ws[f'G{row}'] = item.total_amount if item.total_amount else 0
        ws[f'H{row}'] = item.notes if item.notes else ""
        
        # Применяем границы
        for col in range(1, 9):
            ws[f'{get_column_letter(col)}{row}'].border = thin_border
        
        row += 1
    
    # Итоговая строка
    ws[f'A{row}'] = "ИТОГО:"
    ws[f'A{row}'].font = Font(bold=True)
    ws.merge_cells(f'A{row}:G{row}')
    ws[f'H{row}'] = supply_request.total_amount if supply_request.total_amount else 0
    ws[f'H{row}'].font = Font(bold=True)
    ws[f'A{row}'].border = thin_border
    ws[f'H{row}'].border = thin_border
    
    # Автоматическая ширина столбцов
    for column in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column)
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Генерируем имя файла
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"Заявка_{supply_request.number}_{timestamp}.xlsx"
    
    # Создаем папку АРХИВ если её нет
    archive_dir = os.path.join(settings.MEDIA_ROOT, 'АРХИВ')
    os.makedirs(archive_dir, exist_ok=True)
    
    # Сохраняем файл в папку АРХИВ
    file_path = os.path.join(archive_dir, filename)
    wb.save(file_path)
    
    # Создаем HTTP ответ для скачивания
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    # Читаем сохраненный файл и отправляем в ответе
    with open(file_path, 'rb') as f:
        response.write(f.read())
    
    return response


@login_required
def request_export_pdf(request, pk):
    """Экспорт заявки в PDF"""
    from django.http import HttpResponse
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from datetime import datetime
    import os
    from django.conf import settings
    
    try:
        # Настраиваем шрифты с поддержкой кириллицы
        cyrillic_font = setup_cyrillic_fonts()
        print(f"DEBUG: Экспорт заявки - используется шрифт: {cyrillic_font}")
        
        supply_request = get_object_or_404(SupplyRequest, pk=pk)
        
        # Генерируем имя файла
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"Заявка_{supply_request.number}_{timestamp}.pdf"
        
        # Создаем папку АРХИВ если её нет
        archive_dir = os.path.join(settings.MEDIA_ROOT, 'АРХИВ')
        os.makedirs(archive_dir, exist_ok=True)
        
        # Сохраняем файл в папку АРХИВ
        file_path = os.path.join(archive_dir, filename)
        
        # Создаем PDF документ
        doc = SimpleDocTemplate(file_path, pagesize=landscape(A4))
        story = []
        
        # Стили с поддержкой кириллицы
        styles = getSampleStyleSheet()
        
        # Создаем стили, которые будут использовать настроенные шрифты
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=20,
            alignment=1,  # Центрирование
            fontName=cyrillic_font,
            encoding='utf-8'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=10,
            fontName=cyrillic_font,
            encoding='utf-8'
        )
        
        # Создаем стиль для обычного текста с поддержкой кириллицы
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            fontName=cyrillic_font,
            encoding='utf-8'
        )
        
        # Заголовок документа
        story.append(Paragraph(f"ЗАЯВКА НА ПОСТАВКУ № {supply_request.number}", title_style))
        story.append(Spacer(1, 20))
        
        # Основная информация
        story.append(Paragraph("Основная информация", heading_style))
        
        info_data = [
            ["Номер заявки:", supply_request.number],
            ["Название:", supply_request.title],
            ["Приоритет:", supply_request.get_priority_display()],
            ["Статус:", supply_request.get_status_display()],
            ["Заявитель:", f"{supply_request.requester.last_name} {supply_request.requester.first_name}"],
            ["Поставщик:", supply_request.contractor.name if supply_request.contractor else "Не указан"],
            ["Дата заявки:", supply_request.requested_date.strftime("%d.%m.%Y") if supply_request.requested_date else ""],
            ["Требуемая дата:", supply_request.required_date.strftime("%d.%m.%Y") if supply_request.required_date else ""],
            ["Создана:", supply_request.created_at.strftime("%d.%m.%Y %H:%M") if supply_request.created_at else ""],
            ["Сумма заявки:", f"{supply_request.total_amount} ₽" if supply_request.total_amount else "0 ₽"],
        ]
        
        info_table = Table(info_data, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), cyrillic_font),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        story.append(info_table)
        story.append(Spacer(1, 20))
        
        # Описание и примечания
        if supply_request.description:
            story.append(Paragraph("Описание:", heading_style))
            story.append(Paragraph(supply_request.description, normal_style))
            story.append(Spacer(1, 15))
        
        if supply_request.notes:
            story.append(Paragraph("Примечания:", heading_style))
            story.append(Paragraph(supply_request.notes, normal_style))
            story.append(Spacer(1, 15))
        
        # Позиции заявки
        story.append(Paragraph("Позиции заявки", heading_style))
        
        # Заголовки таблицы позиций
        headers = ["№", "Код ТМЦ", "Наименование ТМЦ", "Количество", "Ед. изм.", "Ориент. цена", "Сумма", "Примечания"]
        
        # Данные позиций
        items_data = [headers]
        for i, item in enumerate(supply_request.items.all(), 1):
            items_data.append([
                str(i),
                item.tmc.code if item.tmc.code else "",
                item.tmc.name if item.tmc.name else "",
                str(item.quantity),
                item.tmc.unit if item.tmc.unit else "",
                str(item.estimated_price) if item.estimated_price else "0",
                str(item.total_amount) if item.total_amount else "0",
                item.notes if item.notes else ""
            ])
        
        # Итоговая строка
        items_data.append([
            "ИТОГО:", "", "", "", "", "", 
            f"{supply_request.total_amount} ₽" if supply_request.total_amount else "0 ₽", ""
        ])
        
        # Создаем таблицу позиций
        items_table = Table(items_data, colWidths=[0.5*inch, 1*inch, 2.5*inch, 0.8*inch, 0.8*inch, 1*inch, 1*inch, 1.5*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), cyrillic_font),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('ALIGN', (2, 1), (2, -2), 'LEFT'),  # Наименование ТМЦ по левому краю
            ('ALIGN', (7, 1), (7, -2), 'LEFT'),  # Примечания по левому краю
        ]))
        
        story.append(items_table)
        
        # Строим PDF
        doc.build(story)
        print(f"DEBUG: PDF успешно создан: {file_path}")
        
        # Создаем HTTP ответ для скачивания
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        # Читаем сохраненный файл и отправляем в ответе
        with open(file_path, 'rb') as f:
            response.write(f.read())
        
        return response
        
    except Exception as e:
        print(f"DEBUG: Ошибка при экспорте заявки в PDF: {e}")
        # Возвращаем ошибку пользователю
        from django.http import HttpResponse
        return HttpResponse(f"Ошибка при создании PDF: {str(e)}", status=500)


@login_required
def request_list_export_excel(request):
    """Экспорт списка заявок в Excel"""
    from django.http import HttpResponse
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter
    from datetime import datetime
    import os
    from django.conf import settings
    
    # Получаем отфильтрованный список заявок
    form = SupplyRequestFilterForm(request.GET)
    request_list = SupplyRequest.objects.select_related('requester', 'contractor').prefetch_related('items__tmc__subcategory__category')
    
    # Применяем фильтры
    if form.is_valid():
        if form.cleaned_data.get('priority'):
            request_list = request_list.filter(priority=form.cleaned_data['priority'])
        if form.cleaned_data.get('status'):
            request_list = request_list.filter(status=form.cleaned_data['status'])
        if form.cleaned_data.get('category'):
            request_list = request_list.filter(items__tmc__subcategory__category=form.cleaned_data['category'])
        if form.cleaned_data.get('subcategory'):
            request_list = request_list.filter(items__tmc__subcategory=form.cleaned_data['subcategory'])
        if form.cleaned_data.get('requested_date_from'):
            request_list = request_list.filter(requested_date__gte=form.cleaned_data['requested_date_from'])
        if form.cleaned_data.get('requested_date_to'):
            request_list = request_list.filter(requested_date__lte=form.cleaned_data['requested_date_to'])
        if form.cleaned_data.get('required_date_from'):
            request_list = request_list.filter(required_date__gte=form.cleaned_data['required_date_from'])
        if form.cleaned_data.get('required_date_to'):
            request_list = request_list.filter(required_date__lte=form.cleaned_data['required_date_to'])
        if form.cleaned_data.get('search'):
            search = form.cleaned_data['search']
            request_list = request_list.filter(
                Q(number__icontains=search) | 
                Q(title__icontains=search) |
                Q(requester__last_name__icontains=search) |
                Q(requester__first_name__icontains=search)
            )
    
    # Применяем сортировку
    ordering = form.cleaned_data.get('ordering', '-created_at') if form.is_valid() else '-created_at'
    if ordering:
        request_list = request_list.order_by(ordering, '-created_at').distinct()
    else:
        request_list = request_list.order_by('-created_at', '-requested_date').distinct()
    
    # Создаем новую книгу Excel
    wb = Workbook()
    ws = wb.active
    ws.title = "Список заявок"
    
    # Стили для заголовков
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    
    # Стили для границ
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Заголовок документа
    ws.merge_cells('A1:H1')
    ws['A1'] = "СПИСОК ЗАЯВОК НА ПОСТАВКУ"
    ws['A1'].font = Font(bold=True, size=16)
    ws['A1'].alignment = Alignment(horizontal="center")
    
    # Информация о фильтрах
    row = 3
    ws[f'A{row}'] = "Параметры фильтрации:"
    ws[f'A{row}'].font = Font(bold=True, size=12)
    ws.merge_cells(f'A{row}:H{row}')
    row += 1
    
    # Добавляем информацию о примененных фильтрах
    filter_info = []
    if form.is_valid():
        if form.cleaned_data.get('priority'):
            filter_info.append(f"Приоритет: {dict(SupplyRequest.PRIORITY_CHOICES)[form.cleaned_data['priority']]}")
        if form.cleaned_data.get('status'):
            filter_info.append(f"Статус: {dict(SupplyRequest.STATUS_CHOICES)[form.cleaned_data['status']]}")
        if form.cleaned_data.get('search'):
            filter_info.append(f"Поиск: {form.cleaned_data['search']}")
        if form.cleaned_data.get('requested_date_from') or form.cleaned_data.get('requested_date_to'):
            date_range = []
            if form.cleaned_data.get('requested_date_from'):
                date_range.append(f"с {form.cleaned_data['requested_date_from'].strftime('%d.%m.%Y')}")
            if form.cleaned_data.get('requested_date_to'):
                date_range.append(f"по {form.cleaned_data['requested_date_to'].strftime('%d.%m.%Y')}")
            filter_info.append(f"Дата заявки: {' '.join(date_range)}")
    
    if filter_info:
        for info in filter_info:
            ws[f'A{row}'] = info
            ws.merge_cells(f'A{row}:H{row}')
            row += 1
    else:
        ws[f'A{row}'] = "Все заявки"
        ws.merge_cells(f'A{row}:H{row}')
        row += 1
    
    # Дата экспорта
    ws[f'A{row}'] = f"Экспорт выполнен: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
    ws.merge_cells(f'A{row}:H{row}')
    row += 2
    
    # Заголовки таблицы
    headers = ["№", "Название", "Заявитель", "Позиций", "Приоритет", "Статус", "Дата заявки", "Сумма"]
    for col, header in enumerate(headers, 1):
        cell = ws[f'{get_column_letter(col)}{row}']
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    row += 1
    
    # Данные заявок
    for i, supply_request in enumerate(request_list, 1):
        # Подсчитываем количество позиций
        items_count = supply_request.items.count()
        
        # Получаем категории ТМЦ
        categories = []
        for item in supply_request.items.all():
            if item.tmc and item.tmc.subcategory and item.tmc.subcategory.category:
                category_name = item.tmc.subcategory.category.name
                if category_name not in categories:
                    categories.append(category_name)
        
        ws[f'A{row}'] = i
        ws[f'B{row}'] = supply_request.title
        ws[f'C{row}'] = f"{supply_request.requester.last_name} {supply_request.requester.first_name}"
        ws[f'D{row}'] = items_count
        ws[f'E{row}'] = supply_request.get_priority_display()
        ws[f'F{row}'] = supply_request.get_status_display()
        ws[f'G{row}'] = supply_request.requested_date.strftime("%d.%m.%Y") if supply_request.requested_date else ""
        ws[f'H{row}'] = supply_request.total_amount if supply_request.total_amount else 0
        
        # Применяем границы
        for col in range(1, 9):
            ws[f'{get_column_letter(col)}{row}'].border = thin_border
        
        row += 1
    
    # Итоговая строка
    total_amount = sum(req.total_amount or 0 for req in request_list)
    total_items = sum(req.items.count() for req in request_list)
    
    ws[f'A{row}'] = "ИТОГО:"
    ws[f'A{row}'].font = Font(bold=True)
    ws.merge_cells(f'A{row}:C{row}')
    ws[f'D{row}'] = total_items
    ws[f'D{row}'].font = Font(bold=True)
    ws[f'H{row}'] = total_amount
    ws[f'H{row}'].font = Font(bold=True)
    
    # Применяем границы к итоговой строке
    for col in range(1, 9):
        ws[f'{get_column_letter(col)}{row}'].border = thin_border
    
    # Автоматическая ширина столбцов
    for column in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column)
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Генерируем имя файла
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"Список_заявок_{timestamp}.xlsx"
    
    # Создаем папку АРХИВ если её нет
    archive_dir = os.path.join(settings.MEDIA_ROOT, 'АРХИВ')
    os.makedirs(archive_dir, exist_ok=True)
    
    # Сохраняем файл в папку АРХИВ
    file_path = os.path.join(archive_dir, filename)
    wb.save(file_path)
    
    # Создаем HTTP ответ для скачивания
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    # Читаем сохраненный файл и отправляем в ответе
    with open(file_path, 'rb') as f:
        response.write(f.read())
    
    return response


@login_required
def request_list_export_pdf(request):
    """Экспорт списка заявок в PDF"""
    from django.http import HttpResponse
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from datetime import datetime
    import os
    from django.conf import settings
    
    try:
        # Настраиваем шрифты с поддержкой кириллицы
        cyrillic_font = setup_cyrillic_fonts()
        print(f"DEBUG: Экспорт списка заявок - используется шрифт: {cyrillic_font}")
        
        # Получаем отфильтрованный список заявок
        form = SupplyRequestFilterForm(request.GET)
        request_list = SupplyRequest.objects.select_related('requester', 'contractor').prefetch_related('items__tmc__subcategory__category')
        
        # Применяем фильтры
        if form.is_valid():
            if form.cleaned_data.get('priority'):
                request_list = request_list.filter(priority=form.cleaned_data['priority'])
            if form.cleaned_data.get('status'):
                request_list = request_list.filter(status=form.cleaned_data['status'])
            if form.cleaned_data.get('category'):
                request_list = request_list.filter(items__tmc__subcategory__category=form.cleaned_data['category'])
            if form.cleaned_data.get('subcategory'):
                request_list = request_list.filter(items__tmc__subcategory=form.cleaned_data['subcategory'])
            if form.cleaned_data.get('requested_date_from'):
                request_list = request_list.filter(requested_date__gte=form.cleaned_data['requested_date_from'])
            if form.cleaned_data.get('requested_date_to'):
                request_list = request_list.filter(requested_date__lte=form.cleaned_data['requested_date_to'])
            if form.cleaned_data.get('required_date_from'):
                request_list = request_list.filter(required_date__gte=form.cleaned_data['required_date_from'])
            if form.cleaned_data.get('required_date_to'):
                request_list = request_list.filter(required_date__lte=form.cleaned_data['required_date_to'])
            if form.cleaned_data.get('search'):
                search = form.cleaned_data['search']
                request_list = request_list.filter(
                    Q(number__icontains=search) | 
                    Q(title__icontains=search) |
                    Q(requester__last_name__icontains=search) |
                    Q(requester__first_name__icontains=search)
                )
        
        # Применяем сортировку
        ordering = form.cleaned_data.get('ordering', '-created_at') if form.is_valid() else '-created_at'
        if ordering:
            request_list = request_list.order_by(ordering, '-created_at').distinct()
        else:
            request_list = request_list.order_by('-created_at', '-requested_date').distinct()
        
        # Генерируем имя файла
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"Список_заявок_{timestamp}.pdf"
        
        # Создаем папку АРХИВ если её нет
        archive_dir = os.path.join(settings.MEDIA_ROOT, 'АРХИВ')
        os.makedirs(archive_dir, exist_ok=True)
        
        # Сохраняем файл в папку АРХИВ
        file_path = os.path.join(archive_dir, filename)
        
        # Создаем PDF документ
        doc = SimpleDocTemplate(file_path, pagesize=landscape(A4))
        story = []
        
        # Стили с поддержкой кириллицы
        styles = getSampleStyleSheet()
        
        # Создаем стили, которые будут использовать настроенные шрифты
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=20,
            alignment=1,  # Центрирование
            fontName=cyrillic_font,
            encoding='utf-8'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=10,
            fontName=cyrillic_font,
            encoding='utf-8'
        )
        
        # Создаем стиль для обычного текста с поддержкой кириллицы
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            fontName=cyrillic_font,
            encoding='utf-8'
        )
        
        # Заголовок документа
        story.append(Paragraph("СПИСОК ЗАЯВОК НА ПОСТАВКУ", title_style))
        story.append(Spacer(1, 20))
        
        # Информация о фильтрах
        story.append(Paragraph("Параметры фильтрации:", heading_style))
        
        filter_info = []
        if form.is_valid():
            if form.cleaned_data.get('priority'):
                filter_info.append(f"Приоритет: {dict(SupplyRequest.PRIORITY_CHOICES)[form.cleaned_data['priority']]}")
            if form.cleaned_data.get('status'):
                filter_info.append(f"Статус: {dict(SupplyRequest.STATUS_CHOICES)[form.cleaned_data['status']]}")
            if form.cleaned_data.get('search'):
                filter_info.append(f"Поиск: {form.cleaned_data['search']}")
            if form.cleaned_data.get('requested_date_from') or form.cleaned_data.get('requested_date_to'):
                date_range = []
                if form.cleaned_data.get('requested_date_from'):
                    date_range.append(f"с {form.cleaned_data['requested_date_from'].strftime('%d.%m.%Y')}")
                if form.cleaned_data.get('requested_date_to'):
                    date_range.append(f"по {form.cleaned_data['requested_date_to'].strftime('%d.%m.%Y')}")
                filter_info.append(f"Дата заявки: {' '.join(date_range)}")
        
        if filter_info:
            for info in filter_info:
                story.append(Paragraph(info, normal_style))
        else:
            story.append(Paragraph("Все заявки", normal_style))
        
        story.append(Paragraph(f"Экспорт выполнен: {datetime.now().strftime('%d.%m.%Y %H:%M')}", normal_style))
        story.append(Spacer(1, 20))
        
        # Заголовки таблицы
        headers = ["№", "Название", "Заявитель", "Позиций", "Приоритет", "Статус", "Дата заявки", "Сумма"]
        
        # Данные заявок
        items_data = [headers]
        for i, supply_request in enumerate(request_list, 1):
            # Подсчитываем количество позиций
            items_count = supply_request.items.count()
            
            items_data.append([
                str(i),
                supply_request.title,
                f"{supply_request.requester.last_name} {supply_request.requester.first_name}",
                str(items_count),
                supply_request.get_priority_display(),
                supply_request.get_status_display(),
                supply_request.requested_date.strftime("%d.%m.%Y") if supply_request.requested_date else "",
                f"{supply_request.total_amount} ₽" if supply_request.total_amount else "0 ₽"
            ])
        
        # Итоговая строка
        total_amount = sum(req.total_amount or 0 for req in request_list)
        total_items = sum(req.items.count() for req in request_list)
        
        items_data.append([
            "ИТОГО:", "", "", str(total_items), "", "", "", f"{total_amount} ₽"
        ])
        
        # Создаем таблицу
        items_table = Table(items_data, colWidths=[0.5*inch, 2.5*inch, 1.5*inch, 0.8*inch, 1*inch, 1*inch, 1*inch, 1*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), cyrillic_font),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('ALIGN', (1, 1), (1, -2), 'LEFT'),  # Название по левому краю
            ('ALIGN', (2, 1), (2, -2), 'LEFT'),  # Заявитель по левому краю
        ]))
        
        story.append(items_table)
        
        # Строим PDF
        doc.build(story)
        print(f"DEBUG: PDF список заявок успешно создан: {file_path}")
        
        # Создаем HTTP ответ для скачивания
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        # Читаем сохраненный файл и отправляем в ответе
        with open(file_path, 'rb') as f:
            response.write(f.read())
        
        return response
        
    except Exception as e:
        print(f"DEBUG: Ошибка при экспорте списка заявок в PDF: {e}")
        # Возвращаем ошибку пользователю
        from django.http import HttpResponse
        return HttpResponse(f"Ошибка при создании PDF: {str(e)}", status=500)


@login_required
def archive_view(request):
    """Просмотр архива экспортированных файлов"""
    import os
    from django.conf import settings
    from datetime import datetime
    
    archive_dir = os.path.join(settings.MEDIA_ROOT, 'АРХИВ')
    
    # Создаем папку если её нет
    os.makedirs(archive_dir, exist_ok=True)
    
    # Получаем список файлов в архиве
    files = []
    if os.path.exists(archive_dir):
        for filename in os.listdir(archive_dir):
            file_path = os.path.join(archive_dir, filename)
            if os.path.isfile(file_path):
                # Получаем информацию о файле
                stat = os.stat(file_path)
                file_size = stat.st_size
                modified_time = datetime.fromtimestamp(stat.st_mtime)
                
                # Определяем тип файла
                if filename.endswith('.xlsx'):
                    file_type = 'Excel'
                    icon_class = 'bi-file-earmark-excel text-success'
                elif filename.endswith('.pdf'):
                    file_type = 'PDF'
                    icon_class = 'bi-file-earmark-pdf text-danger'
                else:
                    file_type = 'Другой'
                    icon_class = 'bi-file-earmark text-secondary'
                
                files.append({
                    'name': filename,
                    'size': file_size,
                    'modified': modified_time,
                    'type': file_type,
                    'icon_class': icon_class,
                    'url': f'/media/АРХИВ/{filename}'
                })
    
    # Сортируем файлы по дате изменения (новые сначала)
    files.sort(key=lambda x: x['modified'], reverse=True)
    
    context = {
        'files': files,
        'title': 'Архив экспортированных файлов'
    }
    
    return render(request, 'supply/requests/archive.html', context)
