from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.http import JsonResponse
from django.db.models import Q, Sum, Count, F
from django.core.paginator import Paginator
from .models import *

# Импорт форм из подмодулей
from .core.forms import (
    TMCCategoryForm, TMCSubcategoryForm, TMCForm, TMCRecipeForm, 
    WarehouseForm, WarehouseTMCForm, TMCFilterForm, WarehouseFilterForm
)
from .documents.forms import (
    DocumentTypeForm, DocumentForm, DocumentItemForm, 
    ContractorTMCForm, DocumentFilterForm
)

"""Дашборд модуля Supply"""
@login_required
def supply_dashboard(request):
    # Статистика ТМЦ
    total_tmc = TMC.objects.filter(is_active=True).count()
    multi_component_tmc = TMC.objects.filter(is_active=True, is_multi_component=True).count()
    categories_count = TMCCategory.objects.filter(is_active=True).count()
    
    # Статистика складов
    total_warehouses = Warehouse.objects.filter(is_active=True).count()
    low_stock_items = WarehouseTMC.objects.filter(
        quantity__lte=F('min_quantity')
    ).count()
    
    # Статистика документов
    total_documents = Document.objects.count()
    pending_documents = Document.objects.filter(status='pending').count()
    completed_documents = Document.objects.filter(status='completed').count()
    
    # Статистика подрядчиков
    total_contractor_tmc = ContractorTMC.objects.filter(availability=True).count()
    
    # Последние записи
    recent_tmc = TMC.objects.filter(is_active=True).order_by('-created_at')[:5]
    recent_documents = Document.objects.order_by('-created_at')[:5]
    recent_warehouses = Warehouse.objects.filter(is_active=True).order_by('-created_at')[:5]
    
    context = {
        'total_tmc': total_tmc,
        'multi_component_tmc': multi_component_tmc,
        'categories_count': categories_count,
        'total_warehouses': total_warehouses,
        'low_stock_items': low_stock_items,
        'total_documents': total_documents,
        'pending_documents': pending_documents,
        'completed_documents': completed_documents,
        'total_contractor_tmc': total_contractor_tmc,
        'recent_tmc': recent_tmc,
        'recent_documents': recent_documents,
        'recent_warehouses': recent_warehouses,
        'title': 'Управление ТМЦ и складами'
    }
    return render(request, 'supply/dashboard.html', context)


# Представления для ТМЦ
"""Список ТМЦ"""
@login_required
def tmc_list(request):
    form = TMCFilterForm(request.GET)
    tmc_list = TMC.objects.filter(is_active=True)
    
    if form.is_valid():
        if form.cleaned_data.get('category'):
            tmc_list = tmc_list.filter(subcategory__category=form.cleaned_data['category'])
        if form.cleaned_data.get('subcategory'):
            tmc_list = tmc_list.filter(subcategory=form.cleaned_data['subcategory'])
        if form.cleaned_data.get('is_multi_component'):
            is_multi = form.cleaned_data['is_multi_component'] == 'True'
            tmc_list = tmc_list.filter(is_multi_component=is_multi)
        if form.cleaned_data.get('search'):
            search = form.cleaned_data['search']
            tmc_list = tmc_list.filter(
                Q(name__icontains=search) | Q(code__icontains=search)
            )
    
    paginator = Paginator(tmc_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'form': form,
        'title': 'Список ТМЦ'
    }
    return render(request, 'supply/tmc_list.html', context)

"""Детальная информация о ТМЦ"""
@login_required
def tmc_detail(request, pk):
    tmc = get_object_or_404(TMC, pk=pk)
    recipes = tmc.recipes.all()
    warehouse_items = WarehouseTMC.objects.filter(tmc=tmc)
    contractor_items = ContractorTMC.objects.filter(tmc=tmc, availability=True)
    
    context = {
        'tmc': tmc,
        'recipes': recipes,
        'warehouse_items': warehouse_items,
        'contractor_items': contractor_items,
        'title': f'ТМЦ: {tmc.name}'
    }
    return render(request, 'supply/tmc_detail.html', context)

"""Создание ТМЦ"""
@login_required
def tmc_create(request):
    if request.method == 'POST':
        form = TMCForm(request.POST)
        if form.is_valid():
            tmc = form.save(commit=False)
            tmc.created_by = request.user
            tmc.save()
            messages.success(request, f'ТМЦ "{tmc.name}" успешно создано!')
            return redirect('supply:tmc_detail', pk=tmc.pk)
    else:
        form = TMCForm()
    
    context = {
        'form': form,
        'title': 'Создание ТМЦ',
        'action': 'create'
    }
    return render(request, 'supply/tmc_form.html', context)

"""Редактирование ТМЦ"""
@login_required
def tmc_edit(request, pk):
    tmc = get_object_or_404(TMC, pk=pk)
    
    if request.method == 'POST':
        form = TMCForm(request.POST, instance=tmc)
        if form.is_valid():
            tmc = form.save()
            messages.success(request, f'ТМЦ "{tmc.name}" успешно обновлено!')
            return redirect('supply:tmc_detail', pk=tmc.pk)
    else:
        form = TMCForm(instance=tmc)
    
    context = {
        'form': form,
        'tmc': tmc,
        'title': f'Редактирование ТМЦ: {tmc.name}',
        'action': 'edit'
    }
    return render(request, 'supply/tmc_form.html', context)

"""Удаление ТМЦ"""
@login_required
def tmc_delete(request, pk):
    tmc = get_object_or_404(TMC, pk=pk)
    
    if request.method == 'POST':
        tmc_name = tmc.name
        tmc.delete()
        messages.success(request, f'ТМЦ "{tmc_name}" успешно удалено!')
        return redirect('supply:tmc_list')
    
    context = {
        'tmc': tmc,
        'title': f'Удаление ТМЦ: {tmc.name}'
    }
    return render(request, 'supply/tmc_confirm_delete.html', context)


# Представления для складов
"""Список складов"""
@login_required
def warehouse_list(request):
    form = WarehouseFilterForm(request.GET)
    warehouse_list = Warehouse.objects.filter(is_active=True)
    
    if form.is_valid():
        if form.cleaned_data.get('is_active'):
            is_active = form.cleaned_data['is_active'] == 'True'
            warehouse_list = warehouse_list.filter(is_active=is_active)
        if form.cleaned_data.get('search'):
            search = form.cleaned_data['search']
            warehouse_list = warehouse_list.filter(
                Q(name__icontains=search) | Q(code__icontains=search)
            )
    
    paginator = Paginator(warehouse_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'form': form,
        'title': 'Список складов'
    }
    return render(request, 'supply/core/warehouse_list.html', context)

"""Детальная информация о складе"""
@login_required
def warehouse_detail(request, pk):
    warehouse = get_object_or_404(Warehouse, pk=pk)
    warehouse_items = WarehouseTMC.objects.filter(warehouse=warehouse)
    documents_from = Document.objects.filter(warehouse_from=warehouse).order_by('-date')[:10]
    documents_to = Document.objects.filter(warehouse_to=warehouse).order_by('-date')[:10]
    
    # Статистика склада
    total_items = warehouse_items.count()
    low_stock_items = warehouse_items.filter(quantity__lte=F('min_quantity')).count()
    total_value = warehouse_items.aggregate(
        total=Sum(F('quantity') * F('average_price'))
    )['total'] or 0
    
    context = {
        'warehouse': warehouse,
        'warehouse_items': warehouse_items,
        'documents_from': documents_from,
        'documents_to': documents_to,
        'total_items': total_items,
        'low_stock_items': low_stock_items,
        'total_value': total_value,
        'title': f'Склад: {warehouse.name}'
    }
    return render(request, 'supply/warehouse_detail.html', context)

"""Создание склада"""
@login_required
def warehouse_create(request):
    if request.method == 'POST':
        form = WarehouseForm(request.POST)
        if form.is_valid():
            warehouse = form.save()
            messages.success(request, f'Склад "{warehouse.name}" успешно создан!')
            return redirect('supply:warehouse_detail', pk=warehouse.pk)
    else:
        form = WarehouseForm()
    
    context = {
        'form': form,
        'title': 'Создание склада',
        'action': 'create'
    }
    return render(request, 'supply/warehouse_form.html', context)

"""Редактирование склада"""
@login_required
def warehouse_edit(request, pk):
    warehouse = get_object_or_404(Warehouse, pk=pk)
    
    if request.method == 'POST':
        form = WarehouseForm(request.POST, instance=warehouse)
        if form.is_valid():
            warehouse = form.save()
            messages.success(request, f'Склад "{warehouse.name}" успешно обновлен!')
            return redirect('supply:warehouse_detail', pk=warehouse.pk)
    else:
        form = WarehouseForm(instance=warehouse)
    
    context = {
        'form': form,
        'warehouse': warehouse,
        'title': f'Редактирование склада: {warehouse.name}',
        'action': 'edit'
    }
    return render(request, 'supply/warehouse_form.html', context)


# Представления для документов
"""Список документов"""
@login_required
def document_list(request):
    form = DocumentFilterForm(request.GET)
    document_list = Document.objects.all()
    
    if form.is_valid():
        if form.cleaned_data.get('document_type'):
            document_list = document_list.filter(document_type=form.cleaned_data['document_type'])
        if form.cleaned_data.get('status'):
            document_list = document_list.filter(status=form.cleaned_data['status'])
        if form.cleaned_data.get('date_from'):
            document_list = document_list.filter(date__gte=form.cleaned_data['date_from'])
        if form.cleaned_data.get('date_to'):
            document_list = document_list.filter(date__lte=form.cleaned_data['date_to'])
        if form.cleaned_data.get('search'):
            search = form.cleaned_data['search']
            document_list = document_list.filter(number__icontains=search)
    
    paginator = Paginator(document_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'form': form,
        'title': 'Список документов'
    }
    return render(request, 'supply/document_list.html', context)

"""Детальная информация о документе"""
@login_required
def document_detail(request, pk):
    document = get_object_or_404(Document, pk=pk)
    items = document.items.all()
    
    # Расчет общей суммы
    total_amount = items.aggregate(total=Sum('total_amount'))['total'] or 0
    
    context = {
        'document': document,
        'items': items,
        'total_amount': total_amount,
        'title': f'Документ: {document.number}'
    }
    return render(request, 'supply/document_detail.html', context)

"""Создание документа"""
@login_required
def document_create(request):
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save(commit=False)
            document.created_by = request.user
            document.save()
            messages.success(request, f'Документ "{document.number}" успешно создан!')
            return redirect('supply:document_detail', pk=document.pk)
    else:
        form = DocumentForm()
    
    context = {
        'form': form,
        'title': 'Создание документа',
        'action': 'create'
    }
    return render(request, 'supply/document_form.html', context)

"""Редактирование документа"""
@login_required
def document_edit(request, pk):
    document = get_object_or_404(Document, pk=pk)
    
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES, instance=document)
        if form.is_valid():
            document = form.save()
            messages.success(request, f'Документ "{document.number}" успешно обновлен!')
            return redirect('supply:document_detail', pk=document.pk)
    else:
        form = DocumentForm(instance=document)
    
    context = {
        'form': form,
        'document': document,
        'title': f'Редактирование документа: {document.number}',
        'action': 'edit'
    }
    return render(request, 'supply/document_form.html', context)


# Представления для категорий
"""Список категорий ТМЦ"""
@login_required
def category_list(request):
    categories = TMCCategory.objects.all()
    active_categories_count = categories.filter(is_active=True).count()
    total_tmc_count = TMC.objects.filter(is_active=True).count()
    
    context = {
        'categories': categories,
        'active_categories_count': active_categories_count,
        'total_tmc_count': total_tmc_count,
        'title': 'Категории ТМЦ'
    }
    return render(request, 'supply/category_list.html', context)

"""Детальная информация о категории"""
@login_required
def category_detail(request, pk):
    category = get_object_or_404(TMCCategory, pk=pk)
    subcategories = category.tmcsubcategory_set.all()
    
    # Получаем все ТМЦ в этой категории
    tmc_in_category = TMC.objects.filter(subcategory__category=category)
    total_tmc_count = tmc_in_category.count()
    active_tmc_count = tmc_in_category.filter(is_active=True).count()
    multi_component_count = tmc_in_category.filter(is_multi_component=True).count()
    recent_tmc = tmc_in_category.filter(is_active=True).order_by('-created_at')[:10]
    
    context = {
        'category': category,
        'subcategories': subcategories,
        'total_tmc_count': total_tmc_count,
        'active_tmc_count': active_tmc_count,
        'multi_component_count': multi_component_count,
        'recent_tmc': recent_tmc,
        'title': f'Категория: {category.name}'
    }
    return render(request, 'supply/category_detail.html', context)


# API представления для AJAX
"""API для получения подкатегорий по категории"""
@login_required
def api_subcategories(request):
    category_id = request.GET.get('category_id')
    if category_id:
        subcategories = TMCSubcategory.objects.filter(
            category_id=category_id, is_active=True
        ).values('id', 'name')
        return JsonResponse({'subcategories': list(subcategories)})
    return JsonResponse({'subcategories': []})

"""API для получения информации о ТМЦ"""
@login_required
def api_tmc_info(request):
    tmc_id = request.GET.get('tmc_id')
    if tmc_id:
        try:
            tmc = TMC.objects.get(id=tmc_id)
            return JsonResponse({
                'name': tmc.name,
                'unit': tmc.unit,
                'purchase_price': float(tmc.purchase_price),
                'sale_price': float(tmc.sale_price),
                'own_price': float(tmc.own_price),
            })
        except TMC.DoesNotExist:
            return JsonResponse({'error': 'ТМЦ не найдено'}, status=404)
    return JsonResponse({'error': 'Не указан ID ТМЦ'}, status=400)
