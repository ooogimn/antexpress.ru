from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q

from .models import Delivery, DeliveryItem, UPD, UPDItem
from .forms import DeliveryForm, DeliveryItemForm, UPDForm, UPDItemForm, DeliveryFilterForm


@login_required
def delivery_list(request):
    """Список доставок"""
    form = DeliveryFilterForm(request.GET)
    delivery_list = Delivery.objects.select_related('contractor').all()
    
    if form.is_valid():
        if form.cleaned_data.get('delivery_type'):
            delivery_list = delivery_list.filter(delivery_type=form.cleaned_data['delivery_type'])
        if form.cleaned_data.get('status'):
            delivery_list = delivery_list.filter(status=form.cleaned_data['status'])
        if form.cleaned_data.get('planned_date_from'):
            delivery_list = delivery_list.filter(planned_date__gte=form.cleaned_data['planned_date_from'])
        if form.cleaned_data.get('planned_date_to'):
            delivery_list = delivery_list.filter(planned_date__lte=form.cleaned_data['planned_date_to'])
        if form.cleaned_data.get('contractor'):
            delivery_list = delivery_list.filter(contractor=form.cleaned_data['contractor'])
        if form.cleaned_data.get('search'):
            search = form.cleaned_data['search']
            delivery_list = delivery_list.filter(
                Q(number__icontains=search) | Q(notes__icontains=search)
            )
    
    delivery_list = delivery_list.order_by('-planned_date', '-created_at')
    
    paginator = Paginator(delivery_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'form': form,
        'title': 'Список доставок'
    }
    return render(request, 'supply/deliveries/delivery_list.html', context)


@login_required
def delivery_detail(request, pk):
    """Детальная информация о доставке"""
    delivery = get_object_or_404(Delivery, pk=pk)
    items = delivery.items.select_related('tmc').all()
    
    context = {
        'delivery': delivery,
        'items': items,
        'title': f'Доставка {delivery.number}'
    }
    return render(request, 'supply/deliveries/delivery_detail.html', context)


@login_required
def delivery_create(request):
    """Создание доставки"""
    from supply.core.models import TMC
    
    if request.method == 'POST':
        form = DeliveryForm(request.POST, user=request.user)
        if form.is_valid():
            delivery = form.save(commit=False)
            delivery.created_by = request.user
            delivery.save()
            messages.success(request, 'Доставка успешно создана.')
            return redirect('supply:deliveries:delivery_detail', pk=delivery.pk)
    else:
        form = DeliveryForm(user=request.user)
    
    context = {
        'form': form,
        'tmc_list': TMC.objects.select_related('subcategory__category').all(),
        'title': 'Создание доставки'
    }
    return render(request, 'supply/deliveries/delivery_form.html', context)


@login_required
def delivery_edit(request, pk):
    """Редактирование доставки"""
    from supply.core.models import TMC
    
    delivery = get_object_or_404(Delivery, pk=pk)
    if request.method == 'POST':
        form = DeliveryForm(request.POST, instance=delivery, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Доставка успешно обновлена.')
            return redirect('supply:deliveries:delivery_detail', pk=delivery.pk)
    else:
        form = DeliveryForm(instance=delivery, user=request.user)
    
    context = {
        'form': form,
        'delivery': delivery,
        'tmc_list': TMC.objects.select_related('subcategory__category').all(),
        'title': f'Редактирование доставки {delivery.number}'
    }
    return render(request, 'supply/deliveries/delivery_form.html', context)


@login_required
def delivery_delete(request, pk):
    """Удаление доставки"""
    delivery = get_object_or_404(Delivery, pk=pk)
    if request.method == 'POST':
        delivery.delete()
        messages.success(request, 'Доставка успешно удалена.')
        return redirect('supply:deliveries:delivery_list')
    
    context = {
        'delivery': delivery,
        'title': 'Удаление доставки'
    }
    return render(request, 'supply/deliveries/delivery_confirm_delete.html', context)


@login_required
def upd_list(request):
    """Список УПД"""
    upds = UPD.objects.select_related('delivery', 'contractor').order_by('-document_date')
    
    paginator = Paginator(upds, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Список УПД'
    }
    return render(request, 'supply/deliveries/upd_list.html', context)


@login_required
def upd_detail(request, pk):
    """Детальная информация об УПД"""
    upd = get_object_or_404(UPD, pk=pk)
    items = upd.items.select_related('tmc').all()
    
    context = {
        'upd': upd,
        'items': items,
        'title': f'УПД {upd.number}'
    }
    return render(request, 'supply/deliveries/upd_detail.html', context)


@login_required
def upd_create(request):
    """Создание УПД"""
    if request.method == 'POST':
        form = UPDForm(request.POST)
        if form.is_valid():
            upd = form.save(commit=False)
            upd.created_by = request.user
            upd.save()
            messages.success(request, 'УПД успешно создан.')
            return redirect('supply:deliveries:upd_detail', pk=upd.pk)
    else:
        form = UPDForm()
    
    context = {
        'form': form,
        'title': 'Создание УПД'
    }
    return render(request, 'supply/deliveries/upd_form.html', context)


@login_required
def upd_edit(request, pk):
    """Редактирование УПД"""
    upd = get_object_or_404(UPD, pk=pk)
    if request.method == 'POST':
        form = UPDForm(request.POST, instance=upd)
        if form.is_valid():
            form.save()
            messages.success(request, 'УПД успешно обновлен.')
            return redirect('supply:deliveries:upd_detail', pk=upd.pk)
    else:
        form = UPDForm(instance=upd)
    
    context = {
        'form': form,
        'upd': upd,
        'title': f'Редактирование УПД {upd.number}'
    }
    return render(request, 'supply/deliveries/upd_form.html', context)
