from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.http import JsonResponse
from django.db.models import Q, Sum, Count, F
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from .models import TMCCategory, TMCSubcategory, TMC, TMCRecipe, Warehouse, WarehouseTMC
from .forms import (
    TMCCategoryForm, TMCSubcategoryForm, TMCForm, TMCRecipeForm, 
    WarehouseForm, WarehouseTMCForm, TMCFilterForm, WarehouseFilterForm
)


@login_required
def tmc_list(request):
    """Список ТМЦ"""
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
    return render(request, 'supply/core/tmc_list.html', context)


@login_required
def tmc_detail(request, pk):
    """Детальная информация о ТМЦ"""
    tmc = get_object_or_404(TMC, pk=pk)
    recipes = tmc.recipes.all()
    warehouse_items = WarehouseTMC.objects.filter(tmc=tmc)
    
    context = {
        'tmc': tmc,
        'recipes': recipes,
        'warehouse_items': warehouse_items,
        'title': f'ТМЦ: {tmc.name}'
    }
    return render(request, 'supply/core/tmc_detail.html', context)


@login_required
def tmc_create(request):
    """Создание нового ТМЦ"""
    if request.method == 'POST':
        form = TMCForm(request.POST)
        if form.is_valid():
            tmc = form.save(commit=False)
            tmc.created_by = request.user
            tmc.save()
            messages.success(request, 'ТМЦ успешно создан.')
            return redirect('supply:core:tmc_detail', pk=tmc.pk)
    else:
        form = TMCForm()
    
    context = {
        'form': form,
        'title': 'Создание ТМЦ'
    }
    return render(request, 'supply/core/tmc_form.html', context)


@login_required
def tmc_edit(request, pk):
    """Редактирование ТМЦ"""
    tmc = get_object_or_404(TMC, pk=pk)
    if request.method == 'POST':
        form = TMCForm(request.POST, instance=tmc)
        if form.is_valid():
            form.save()
            messages.success(request, 'ТМЦ успешно обновлен.')
            return redirect('supply:core:tmc_detail', pk=tmc.pk)
    else:
        form = TMCForm(instance=tmc)
    
    context = {
        'form': form,
        'tmc': tmc,
        'title': f'Редактирование ТМЦ: {tmc.name}'
    }
    return render(request, 'supply/core/tmc_form.html', context)


@login_required
def tmc_delete(request, pk):
    """Удаление ТМЦ"""
    tmc = get_object_or_404(TMC, pk=pk)
    if request.method == 'POST':
        tmc.is_active = False
        tmc.save()
        messages.success(request, 'ТМЦ успешно удален.')
        return redirect('supply:core:tmc_list')
    
    context = {
        'tmc': tmc,
        'title': f'Удаление ТМЦ: {tmc.name}'
    }
    return render(request, 'supply/core/tmc_confirm_delete.html', context)


@login_required
def category_list(request):
    """Список категорий ТМЦ"""
    categories = TMCCategory.objects.filter(is_active=True)
    
    context = {
        'categories': categories,
        'title': 'Категории ТМЦ'
    }
    return render(request, 'supply/core/category_list.html', context)


@login_required
def category_detail(request, pk):
    """Детальная информация о категории"""
    category = get_object_or_404(TMCCategory, pk=pk)
    subcategories = category.tmcsubcategory_set.filter(is_active=True)
    tmc_list = TMC.objects.filter(subcategory__category=category, is_active=True)
    
    context = {
        'category': category,
        'subcategories': subcategories,
        'tmc_list': tmc_list,
        'title': f'Категория: {category.name}'
    }
    return render(request, 'supply/core/category_detail.html', context)


@login_required
def category_create(request):
    """Создание новой категории"""
    if request.method == 'POST':
        form = TMCCategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(request, 'Категория успешно создана.')
            return redirect('supply:core:category_detail', pk=category.pk)
    else:
        form = TMCCategoryForm()
    
    context = {
        'form': form,
        'title': 'Создание категории ТМЦ'
    }
    return render(request, 'supply/core/category_form.html', context)


@login_required
def warehouse_list(request):
    """Список складов"""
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


@login_required
def warehouse_detail(request, pk):
    """Детальная информация о складе"""
    warehouse = get_object_or_404(Warehouse, pk=pk)
    warehouse_items = WarehouseTMC.objects.filter(warehouse=warehouse)
    
    # Добавляем total_value для каждого элемента
    for item in warehouse_items:
        item.total_value = item.quantity * item.average_price
    
    # Статистика
    total_items = warehouse_items.count()
    low_stock_items = warehouse_items.filter(quantity__lte=F('min_quantity')).count()
    total_value = warehouse_items.aggregate(
        total=Sum(F('quantity') * F('average_price'))
    )['total'] or 0
    
    context = {
        'warehouse': warehouse,
        'warehouse_items': warehouse_items,
        'total_items': total_items,
        'low_stock_items': low_stock_items,
        'total_value': total_value,
        'title': f'Склад: {warehouse.name}'
    }
    return render(request, 'supply/core/warehouse_detail.html', context)


@login_required
def warehouse_create(request):
    """Создание нового склада"""
    if request.method == 'POST':
        form = WarehouseForm(request.POST)
        if form.is_valid():
            warehouse = form.save()
            messages.success(request, 'Склад успешно создан.')
            return redirect('supply:core:warehouse_detail', pk=warehouse.pk)
    else:
        form = WarehouseForm()
    
    context = {
        'form': form,
        'title': 'Создание склада'
    }
    return render(request, 'supply/core/warehouse_form.html', context)


@login_required
def warehouse_edit(request, pk):
    """Редактирование склада"""
    warehouse = get_object_or_404(Warehouse, pk=pk)
    if request.method == 'POST':
        form = WarehouseForm(request.POST, instance=warehouse)
        if form.is_valid():
            form.save()
            messages.success(request, 'Склад успешно обновлен.')
            return redirect('supply:core:warehouse_detail', pk=warehouse.pk)
    else:
        form = WarehouseForm(instance=warehouse)
    
    context = {
        'form': form,
        'warehouse': warehouse,
        'title': f'Редактирование склада: {warehouse.name}'
    }
    return render(request, 'supply/core/warehouse_form.html', context)


# API endpoints
@login_required
@require_http_methods(["GET"])
def api_subcategories(request):
    """API для получения подкатегорий по категории"""
    category_id = request.GET.get('category_id')
    if category_id:
        subcategories = TMCSubcategory.objects.filter(
            category_id=category_id, is_active=True
        ).values('id', 'name', 'code')
        return JsonResponse({'subcategories': list(subcategories)})
    return JsonResponse({'subcategories': []})


@login_required
@require_http_methods(["GET"])
def api_tmc_info(request):
    """API для получения информации о ТМЦ"""
    tmc_id = request.GET.get('tmc_id')
    if tmc_id:
        try:
            tmc = TMC.objects.get(id=tmc_id, is_active=True)
            data = {
                'id': tmc.id,
                'name': tmc.name,
                'code': tmc.code,
                'unit': tmc.unit,
                'purchase_price': float(tmc.purchase_price),
                'sale_price': float(tmc.sale_price),
                'own_price': float(tmc.own_price),
            }
            return JsonResponse(data)
        except TMC.DoesNotExist:
            return JsonResponse({'error': 'ТМЦ не найден'}, status=404)
    return JsonResponse({'error': 'Не указан ID ТМЦ'}, status=400)


@login_required
@require_http_methods(["GET"])
def api_tmc_list(request):
    """API для получения списка ТМЦ"""
    search = request.GET.get('search', '')
    category_id = request.GET.get('category_id')
    subcategory_id = request.GET.get('subcategory_id')
    
    tmc_queryset = TMC.objects.filter(is_active=True).select_related('subcategory__category')
    
    if search:
        tmc_queryset = tmc_queryset.filter(
            Q(name__icontains=search) | Q(code__icontains=search)
        )
    
    if category_id:
        tmc_queryset = tmc_queryset.filter(subcategory__category_id=category_id)
    
    if subcategory_id:
        tmc_queryset = tmc_queryset.filter(subcategory_id=subcategory_id)
    
    # Ограничиваем количество результатов для производительности
    tmc_list = tmc_queryset[:100].values(
        'id', 'name', 'code', 'unit', 'purchase_price', 'sale_price', 'own_price'
    )
    
    return JsonResponse({'tmc_list': list(tmc_list)})


@login_required
@require_http_methods(["POST"])
def api_quick_tmc_create(request):
    """API для быстрого создания ТМЦ"""
    from .forms import QuickTMCForm
    import json
    
    try:
        # Получаем данные из POST запроса
        if request.content_type == 'application/json':
            data = json.loads(request.body)
        else:
            data = request.POST.dict()
        
        # Создаем форму с данными
        form = QuickTMCForm(data, user=request.user)
        
        if form.is_valid():
            # Устанавливаем пользователя как создателя
            tmc = form.save(commit=False)
            tmc.created_by = request.user
            tmc.save()
            
            return JsonResponse({
                'success': True,
                'tmc': {
                    'id': tmc.id,
                    'name': tmc.name,
                    'code': tmc.code,
                    'unit': tmc.unit,
                    'purchase_price': float(tmc.purchase_price),
                    'sale_price': float(tmc.sale_price),
                    'own_price': float(tmc.own_price),
                },
                'message': 'ТМЦ успешно создан'
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors,
                'message': 'Ошибки валидации формы'
            }, status=400)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Неверный формат JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Ошибка сервера: {str(e)}'
        }, status=500)


@login_required
@require_http_methods(["GET"])
def api_subcategories_list(request):
    """API для получения списка подкатегорий"""
    category_id = request.GET.get('category_id')
    
    subcategories = TMCSubcategory.objects.filter(is_active=True)
    
    if category_id:
        subcategories = subcategories.filter(category_id=category_id)
    
    subcategories_list = subcategories.values('id', 'name', 'code', 'category__name').order_by('name')
    
    return JsonResponse({'subcategories': list(subcategories_list)})



from django.contrib import messages
from django.urls import reverse
from django.http import JsonResponse
from django.db.models import Q, Sum, Count, F
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from .models import TMCCategory, TMCSubcategory, TMC, TMCRecipe, Warehouse, WarehouseTMC
from .forms import (
    TMCCategoryForm, TMCSubcategoryForm, TMCForm, TMCRecipeForm, 
    WarehouseForm, WarehouseTMCForm, TMCFilterForm, WarehouseFilterForm
)


@login_required
def tmc_list(request):
    """Список ТМЦ"""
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
    return render(request, 'supply/core/tmc_list.html', context)


@login_required
def tmc_detail(request, pk):
    """Детальная информация о ТМЦ"""
    tmc = get_object_or_404(TMC, pk=pk)
    recipes = tmc.recipes.all()
    warehouse_items = WarehouseTMC.objects.filter(tmc=tmc)
    
    context = {
        'tmc': tmc,
        'recipes': recipes,
        'warehouse_items': warehouse_items,
        'title': f'ТМЦ: {tmc.name}'
    }
    return render(request, 'supply/core/tmc_detail.html', context)


@login_required
def tmc_create(request):
    """Создание нового ТМЦ"""
    if request.method == 'POST':
        form = TMCForm(request.POST)
        if form.is_valid():
            tmc = form.save(commit=False)
            tmc.created_by = request.user
            tmc.save()
            messages.success(request, 'ТМЦ успешно создан.')
            return redirect('supply:core:tmc_detail', pk=tmc.pk)
    else:
        form = TMCForm()
    
    context = {
        'form': form,
        'title': 'Создание ТМЦ'
    }
    return render(request, 'supply/core/tmc_form.html', context)


@login_required
def tmc_edit(request, pk):
    """Редактирование ТМЦ"""
    tmc = get_object_or_404(TMC, pk=pk)
    if request.method == 'POST':
        form = TMCForm(request.POST, instance=tmc)
        if form.is_valid():
            form.save()
            messages.success(request, 'ТМЦ успешно обновлен.')
            return redirect('supply:core:tmc_detail', pk=tmc.pk)
    else:
        form = TMCForm(instance=tmc)
    
    context = {
        'form': form,
        'tmc': tmc,
        'title': f'Редактирование ТМЦ: {tmc.name}'
    }
    return render(request, 'supply/core/tmc_form.html', context)


@login_required
def tmc_delete(request, pk):
    """Удаление ТМЦ"""
    tmc = get_object_or_404(TMC, pk=pk)
    if request.method == 'POST':
        tmc.is_active = False
        tmc.save()
        messages.success(request, 'ТМЦ успешно удален.')
        return redirect('supply:core:tmc_list')
    
    context = {
        'tmc': tmc,
        'title': f'Удаление ТМЦ: {tmc.name}'
    }
    return render(request, 'supply/core/tmc_confirm_delete.html', context)


@login_required
def category_list(request):
    """Список категорий ТМЦ"""
    categories = TMCCategory.objects.filter(is_active=True)
    
    context = {
        'categories': categories,
        'title': 'Категории ТМЦ'
    }
    return render(request, 'supply/core/category_list.html', context)


@login_required
def category_detail(request, pk):
    """Детальная информация о категории"""
    category = get_object_or_404(TMCCategory, pk=pk)
    subcategories = category.tmcsubcategory_set.filter(is_active=True)
    tmc_list = TMC.objects.filter(subcategory__category=category, is_active=True)
    
    context = {
        'category': category,
        'subcategories': subcategories,
        'tmc_list': tmc_list,
        'title': f'Категория: {category.name}'
    }
    return render(request, 'supply/core/category_detail.html', context)


@login_required
def category_create(request):
    """Создание новой категории"""
    if request.method == 'POST':
        form = TMCCategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(request, 'Категория успешно создана.')
            return redirect('supply:core:category_detail', pk=category.pk)
    else:
        form = TMCCategoryForm()
    
    context = {
        'form': form,
        'title': 'Создание категории ТМЦ'
    }
    return render(request, 'supply/core/category_form.html', context)


@login_required
def warehouse_list(request):
    """Список складов"""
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


@login_required
def warehouse_detail(request, pk):
    """Детальная информация о складе"""
    warehouse = get_object_or_404(Warehouse, pk=pk)
    warehouse_items = WarehouseTMC.objects.filter(warehouse=warehouse)
    
    # Статистика
    total_items = warehouse_items.count()
    low_stock_items = warehouse_items.filter(quantity__lte=F('min_quantity')).count()
    total_value = warehouse_items.aggregate(
        total=Sum(F('quantity') * F('average_price'))
    )['total'] or 0
    
    context = {
        'warehouse': warehouse,
        'warehouse_items': warehouse_items,
        'total_items': total_items,
        'low_stock_items': low_stock_items,
        'total_value': total_value,
        'title': f'Склад: {warehouse.name}'
    }
    return render(request, 'supply/core/warehouse_detail.html', context)


@login_required
def warehouse_create(request):
    """Создание нового склада"""
    if request.method == 'POST':
        form = WarehouseForm(request.POST)
        if form.is_valid():
            warehouse = form.save()
            messages.success(request, 'Склад успешно создан.')
            return redirect('supply:core:warehouse_detail', pk=warehouse.pk)
    else:
        form = WarehouseForm()
    
    context = {
        'form': form,
        'title': 'Создание склада'
    }
    return render(request, 'supply/core/warehouse_form.html', context)


@login_required
def warehouse_edit(request, pk):
    """Редактирование склада"""
    warehouse = get_object_or_404(Warehouse, pk=pk)
    if request.method == 'POST':
        form = WarehouseForm(request.POST, instance=warehouse)
        if form.is_valid():
            form.save()
            messages.success(request, 'Склад успешно обновлен.')
            return redirect('supply:core:warehouse_detail', pk=warehouse.pk)
    else:
        form = WarehouseForm(instance=warehouse)
    
    context = {
        'form': form,
        'warehouse': warehouse,
        'title': f'Редактирование склада: {warehouse.name}'
    }
    return render(request, 'supply/core/warehouse_form.html', context)


# API endpoints
@login_required
@require_http_methods(["GET"])
def api_subcategories(request):
    """API для получения подкатегорий по категории"""
    category_id = request.GET.get('category_id')
    if category_id:
        subcategories = TMCSubcategory.objects.filter(
            category_id=category_id, is_active=True
        ).values('id', 'name', 'code')
        return JsonResponse({'subcategories': list(subcategories)})
    return JsonResponse({'subcategories': []})


@login_required
@require_http_methods(["GET"])
def api_tmc_info(request):
    """API для получения информации о ТМЦ"""
    tmc_id = request.GET.get('tmc_id')
    if tmc_id:
        try:
            tmc = TMC.objects.get(id=tmc_id, is_active=True)
            data = {
                'id': tmc.id,
                'name': tmc.name,
                'code': tmc.code,
                'unit': tmc.unit,
                'purchase_price': float(tmc.purchase_price),
                'sale_price': float(tmc.sale_price),
                'own_price': float(tmc.own_price),
            }
            return JsonResponse(data)
        except TMC.DoesNotExist:
            return JsonResponse({'error': 'ТМЦ не найден'}, status=404)
    return JsonResponse({'error': 'Не указан ID ТМЦ'}, status=400)


@login_required
@require_http_methods(["GET"])
def api_tmc_list(request):
    """API для получения списка ТМЦ"""
    search = request.GET.get('search', '')
    category_id = request.GET.get('category_id')
    subcategory_id = request.GET.get('subcategory_id')
    
    tmc_queryset = TMC.objects.filter(is_active=True).select_related('subcategory__category')
    
    if search:
        tmc_queryset = tmc_queryset.filter(
            Q(name__icontains=search) | Q(code__icontains=search)
        )
    
    if category_id:
        tmc_queryset = tmc_queryset.filter(subcategory__category_id=category_id)
    
    if subcategory_id:
        tmc_queryset = tmc_queryset.filter(subcategory_id=subcategory_id)
    
    # Ограничиваем количество результатов для производительности
    tmc_list = tmc_queryset[:100].values(
        'id', 'name', 'code', 'unit', 'purchase_price', 'sale_price', 'own_price'
    )
    
    return JsonResponse({'tmc_list': list(tmc_list)})


@login_required
@require_http_methods(["POST"])
def api_quick_tmc_create(request):
    """API для быстрого создания ТМЦ"""
    from .forms import QuickTMCForm
    import json
    
    try:
        # Получаем данные из POST запроса
        if request.content_type == 'application/json':
            data = json.loads(request.body)
        else:
            data = request.POST.dict()
        
        # Создаем форму с данными
        form = QuickTMCForm(data, user=request.user)
        
        if form.is_valid():
            # Устанавливаем пользователя как создателя
            tmc = form.save(commit=False)
            tmc.created_by = request.user
            tmc.save()
            
            return JsonResponse({
                'success': True,
                'tmc': {
                    'id': tmc.id,
                    'name': tmc.name,
                    'code': tmc.code,
                    'unit': tmc.unit,
                    'purchase_price': float(tmc.purchase_price),
                    'sale_price': float(tmc.sale_price),
                    'own_price': float(tmc.own_price),
                },
                'message': 'ТМЦ успешно создан'
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors,
                'message': 'Ошибки валидации формы'
            }, status=400)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Неверный формат JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Ошибка сервера: {str(e)}'
        }, status=500)


@login_required
@require_http_methods(["GET"])
def api_subcategories_list(request):
    """API для получения списка подкатегорий"""
    category_id = request.GET.get('category_id')
    
    subcategories = TMCSubcategory.objects.filter(is_active=True)
    
    if category_id:
        subcategories = subcategories.filter(category_id=category_id)
    
    subcategories_list = subcategories.values('id', 'name', 'code', 'category__name').order_by('name')
    
    return JsonResponse({'subcategories': list(subcategories_list)})


