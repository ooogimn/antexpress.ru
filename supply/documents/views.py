from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.http import JsonResponse
from django.db.models import Q, Sum, Count
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from .models import DocumentType, Document, DocumentItem, ContractorTMC
from .forms import (
    DocumentTypeForm, DocumentForm, DocumentItemForm, 
    ContractorTMCForm, DocumentFilterForm
)
from django.utils import timezone


@login_required
def document_list(request):
    """Список документов"""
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
            document_list = document_list.filter(
                Q(number__icontains=search) | 
                Q(contractor__name__icontains=search) |
                Q(employee__last_name__icontains=search) |
                Q(employee__first_name__icontains=search)
            )
    
    paginator = Paginator(document_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'form': form,
        'title': 'Список документов'
    }
    return render(request, 'supply/documents/document_list.html', context)


@login_required
def document_detail(request, pk):
    """Детальная информация о документе"""
    document = get_object_or_404(Document, pk=pk)
    items = document.items.all()
    
    # Статистика
    total_items = items.count()
    total_amount = items.aggregate(total=Sum('total_amount'))['total'] or 0
    
    context = {
        'document': document,
        'items': items,
        'total_items': total_items,
        'total_amount': total_amount,
        'title': f'Документ: {document.number}'
    }
    return render(request, 'supply/documents/document_detail.html', context)


@login_required
def document_create(request):
    """Создание нового документа"""
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save(commit=False)
            document.created_by = request.user
            document.save()
            messages.success(request, 'Документ успешно создан.')
            return redirect('supply:document_detail', pk=document.pk)
    else:
        form = DocumentForm()
    
    context = {
        'form': form,
        'title': 'Создание документа'
    }
    return render(request, 'supply/documents/document_form.html', context)


@login_required
def document_edit(request, pk):
    """Редактирование документа"""
    document = get_object_or_404(Document, pk=pk)
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES, instance=document)
        if form.is_valid():
            form.save()
            messages.success(request, 'Документ успешно обновлен.')
            return redirect('supply:document_detail', pk=document.pk)
    else:
        form = DocumentForm(instance=document)
    
    context = {
        'form': form,
        'document': document,
        'title': f'Редактирование документа: {document.number}'
    }
    return render(request, 'supply/documents/document_form.html', context)


@login_required
def document_delete(request, pk):
    """Удаление документа"""
    document = get_object_or_404(Document, pk=pk)
    if request.method == 'POST':
        document.delete()
        messages.success(request, 'Документ успешно удален.')
        return redirect('supply:document_list')
    
    context = {
        'document': document,
        'title': f'Удаление документа: {document.number}'
    }
    return render(request, 'supply/documents/document_confirm_delete.html', context)


@login_required
def document_approve(request, pk):
    """Утверждение документа"""
    document = get_object_or_404(Document, pk=pk)
    if request.method == 'POST':
        document.status = 'approved'
        document.approved_by = request.user
        document.approved_at = timezone.now()
        document.save()
        messages.success(request, 'Документ успешно утвержден.')
        return redirect('supply:document_detail', pk=document.pk)
    
    context = {
        'document': document,
        'title': f'Утверждение документа: {document.number}'
    }
    return render(request, 'supply/documents/document_approve.html', context)


@login_required
def document_type_list(request):
    """Список типов документов"""
    document_types = DocumentType.objects.filter(is_active=True)
    
    context = {
        'document_types': document_types,
        'title': 'Типы документов'
    }
    return render(request, 'supply/documents/document_type_list.html', context)


@login_required
def document_type_create(request):
    """Создание нового типа документа"""
    if request.method == 'POST':
        form = DocumentTypeForm(request.POST)
        if form.is_valid():
            document_type = form.save()
            messages.success(request, 'Тип документа успешно создан.')
            return redirect('supply:document_type_list')
    else:
        form = DocumentTypeForm()
    
    context = {
        'form': form,
        'title': 'Создание типа документа'
    }
    return render(request, 'supply/documents/document_type_form.html', context)


@login_required
def document_type_edit(request, pk):
    """Редактирование типа документа"""
    document_type = get_object_or_404(DocumentType, pk=pk)
    if request.method == 'POST':
        form = DocumentTypeForm(request.POST, instance=document_type)
        if form.is_valid():
            form.save()
            messages.success(request, 'Тип документа успешно обновлен.')
            return redirect('supply:document_type_list')
    else:
        form = DocumentTypeForm(instance=document_type)
    
    context = {
        'form': form,
        'document_type': document_type,
        'title': f'Редактирование типа документа: {document_type.name}'
    }
    return render(request, 'supply/documents/document_type_form.html', context)


@login_required
def contractor_tmc_list(request):
    """Список ТМЦ у контрагентов"""
    contractor_tmc_list = ContractorTMC.objects.all()
    
    # Фильтрация
    contractor_id = request.GET.get('contractor_id')
    if contractor_id:
        contractor_tmc_list = contractor_tmc_list.filter(contractor_id=contractor_id)
    
    availability = request.GET.get('availability')
    if availability:
        contractor_tmc_list = contractor_tmc_list.filter(availability=availability == 'True')
    
    search = request.GET.get('search')
    if search:
        contractor_tmc_list = contractor_tmc_list.filter(
            Q(contractor__name__icontains=search) |
            Q(tmc__name__icontains=search) |
            Q(tmc__code__icontains=search)
        )
    
    paginator = Paginator(contractor_tmc_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'ТМЦ у контрагентов'
    }
    return render(request, 'supply/contractor_tmc_list.html', context)


@login_required
def contractor_tmc_create(request):
    """Создание записи ТМЦ у контрагента"""
    if request.method == 'POST':
        form = ContractorTMCForm(request.POST)
        if form.is_valid():
            contractor_tmc = form.save()
            messages.success(request, 'Запись ТМЦ у контрагента успешно создана.')
            return redirect('supply:contractor_tmc_list')
    else:
        form = ContractorTMCForm()
    
    context = {
        'form': form,
        'title': 'Создание записи ТМЦ у контрагента'
    }
    return render(request, 'supply/contractor_tmc_form.html', context)


@login_required
def contractor_tmc_edit(request, pk):
    """Редактирование записи ТМЦ у контрагента"""
    contractor_tmc = get_object_or_404(ContractorTMC, pk=pk)
    if request.method == 'POST':
        form = ContractorTMCForm(request.POST, instance=contractor_tmc)
        if form.is_valid():
            form.save()
            messages.success(request, 'Запись ТМЦ у контрагента успешно обновлена.')
            return redirect('supply:contractor_tmc_list')
    else:
        form = ContractorTMCForm(instance=contractor_tmc)
    
    context = {
        'form': form,
        'contractor_tmc': contractor_tmc,
        'title': f'Редактирование записи ТМЦ у контрагента'
    }
    return render(request, 'supply/contractor_tmc_form.html', context)


@login_required
def contractor_tmc_delete(request, pk):
    """Удаление записи ТМЦ у контрагента"""
    contractor_tmc = get_object_or_404(ContractorTMC, pk=pk)
    if request.method == 'POST':
        contractor_tmc.delete()
        messages.success(request, 'Запись ТМЦ у контрагента успешно удалена.')
        return redirect('supply:contractor_tmc_list')
    
    context = {
        'contractor_tmc': contractor_tmc,
        'title': 'Удаление записи ТМЦ у контрагента'
    }
    return render(request, 'supply/contractor_tmc_confirm_delete.html', context)


# API endpoints
@login_required
@require_http_methods(["GET"])
def api_document_types(request):
    """API для получения типов документов"""
    document_types = DocumentType.objects.filter(is_active=True).values('id', 'name', 'code')
    return JsonResponse({'document_types': list(document_types)})


@login_required
@require_http_methods(["GET"])
def api_contractor_tmc(request):
    """API для получения ТМЦ у контрагента"""
    contractor_id = request.GET.get('contractor_id')
    if contractor_id:
        contractor_tmc = ContractorTMC.objects.filter(
            contractor_id=contractor_id, availability=True
        ).select_related('tmc').values(
            'id', 'tmc__id', 'tmc__name', 'tmc__code', 'tmc__unit', 
            'price', 'delivery_time'
        )
        return JsonResponse({'contractor_tmc': list(contractor_tmc)})
    return JsonResponse({'contractor_tmc': []})



from django.contrib import messages
from django.urls import reverse
from django.http import JsonResponse
from django.db.models import Q, Sum, Count
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from .models import DocumentType, Document, DocumentItem, ContractorTMC
from .forms import (
    DocumentTypeForm, DocumentForm, DocumentItemForm, 
    ContractorTMCForm, DocumentFilterForm
)
from django.utils import timezone


@login_required
def document_list(request):
    """Список документов"""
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
            document_list = document_list.filter(
                Q(number__icontains=search) | 
                Q(contractor__name__icontains=search) |
                Q(employee__last_name__icontains=search) |
                Q(employee__first_name__icontains=search)
            )
    
    paginator = Paginator(document_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'form': form,
        'title': 'Список документов'
    }
    return render(request, 'supply/documents/document_list.html', context)


@login_required
def document_detail(request, pk):
    """Детальная информация о документе"""
    document = get_object_or_404(Document, pk=pk)
    items = document.items.all()
    
    # Статистика
    total_items = items.count()
    total_amount = items.aggregate(total=Sum('total_amount'))['total'] or 0
    
    context = {
        'document': document,
        'items': items,
        'total_items': total_items,
        'total_amount': total_amount,
        'title': f'Документ: {document.number}'
    }
    return render(request, 'supply/documents/document_detail.html', context)


@login_required
def document_create(request):
    """Создание нового документа"""
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save(commit=False)
            document.created_by = request.user
            document.save()
            messages.success(request, 'Документ успешно создан.')
            return redirect('supply:document_detail', pk=document.pk)
    else:
        form = DocumentForm()
    
    context = {
        'form': form,
        'title': 'Создание документа'
    }
    return render(request, 'supply/documents/document_form.html', context)


@login_required
def document_edit(request, pk):
    """Редактирование документа"""
    document = get_object_or_404(Document, pk=pk)
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES, instance=document)
        if form.is_valid():
            form.save()
            messages.success(request, 'Документ успешно обновлен.')
            return redirect('supply:document_detail', pk=document.pk)
    else:
        form = DocumentForm(instance=document)
    
    context = {
        'form': form,
        'document': document,
        'title': f'Редактирование документа: {document.number}'
    }
    return render(request, 'supply/documents/document_form.html', context)


@login_required
def document_delete(request, pk):
    """Удаление документа"""
    document = get_object_or_404(Document, pk=pk)
    if request.method == 'POST':
        document.delete()
        messages.success(request, 'Документ успешно удален.')
        return redirect('supply:document_list')
    
    context = {
        'document': document,
        'title': f'Удаление документа: {document.number}'
    }
    return render(request, 'supply/documents/document_confirm_delete.html', context)


@login_required
def document_approve(request, pk):
    """Утверждение документа"""
    document = get_object_or_404(Document, pk=pk)
    if request.method == 'POST':
        document.status = 'approved'
        document.approved_by = request.user
        document.approved_at = timezone.now()
        document.save()
        messages.success(request, 'Документ успешно утвержден.')
        return redirect('supply:document_detail', pk=document.pk)
    
    context = {
        'document': document,
        'title': f'Утверждение документа: {document.number}'
    }
    return render(request, 'supply/documents/document_approve.html', context)


@login_required
def document_type_list(request):
    """Список типов документов"""
    document_types = DocumentType.objects.filter(is_active=True)
    
    context = {
        'document_types': document_types,
        'title': 'Типы документов'
    }
    return render(request, 'supply/documents/document_type_list.html', context)


@login_required
def document_type_create(request):
    """Создание нового типа документа"""
    if request.method == 'POST':
        form = DocumentTypeForm(request.POST)
        if form.is_valid():
            document_type = form.save()
            messages.success(request, 'Тип документа успешно создан.')
            return redirect('supply:document_type_list')
    else:
        form = DocumentTypeForm()
    
    context = {
        'form': form,
        'title': 'Создание типа документа'
    }
    return render(request, 'supply/documents/document_type_form.html', context)


@login_required
def document_type_edit(request, pk):
    """Редактирование типа документа"""
    document_type = get_object_or_404(DocumentType, pk=pk)
    if request.method == 'POST':
        form = DocumentTypeForm(request.POST, instance=document_type)
        if form.is_valid():
            form.save()
            messages.success(request, 'Тип документа успешно обновлен.')
            return redirect('supply:document_type_list')
    else:
        form = DocumentTypeForm(instance=document_type)
    
    context = {
        'form': form,
        'document_type': document_type,
        'title': f'Редактирование типа документа: {document_type.name}'
    }
    return render(request, 'supply/documents/document_type_form.html', context)


@login_required
def contractor_tmc_list(request):
    """Список ТМЦ у контрагентов"""
    contractor_tmc_list = ContractorTMC.objects.all()
    
    # Фильтрация
    contractor_id = request.GET.get('contractor_id')
    if contractor_id:
        contractor_tmc_list = contractor_tmc_list.filter(contractor_id=contractor_id)
    
    availability = request.GET.get('availability')
    if availability:
        contractor_tmc_list = contractor_tmc_list.filter(availability=availability == 'True')
    
    search = request.GET.get('search')
    if search:
        contractor_tmc_list = contractor_tmc_list.filter(
            Q(contractor__name__icontains=search) |
            Q(tmc__name__icontains=search) |
            Q(tmc__code__icontains=search)
        )
    
    paginator = Paginator(contractor_tmc_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'ТМЦ у контрагентов'
    }
    return render(request, 'supply/contractor_tmc_list.html', context)


@login_required
def contractor_tmc_create(request):
    """Создание записи ТМЦ у контрагента"""
    if request.method == 'POST':
        form = ContractorTMCForm(request.POST)
        if form.is_valid():
            contractor_tmc = form.save()
            messages.success(request, 'Запись ТМЦ у контрагента успешно создана.')
            return redirect('supply:contractor_tmc_list')
    else:
        form = ContractorTMCForm()
    
    context = {
        'form': form,
        'title': 'Создание записи ТМЦ у контрагента'
    }
    return render(request, 'supply/contractor_tmc_form.html', context)


@login_required
def contractor_tmc_edit(request, pk):
    """Редактирование записи ТМЦ у контрагента"""
    contractor_tmc = get_object_or_404(ContractorTMC, pk=pk)
    if request.method == 'POST':
        form = ContractorTMCForm(request.POST, instance=contractor_tmc)
        if form.is_valid():
            form.save()
            messages.success(request, 'Запись ТМЦ у контрагента успешно обновлена.')
            return redirect('supply:contractor_tmc_list')
    else:
        form = ContractorTMCForm(instance=contractor_tmc)
    
    context = {
        'form': form,
        'contractor_tmc': contractor_tmc,
        'title': f'Редактирование записи ТМЦ у контрагента'
    }
    return render(request, 'supply/contractor_tmc_form.html', context)


@login_required
def contractor_tmc_delete(request, pk):
    """Удаление записи ТМЦ у контрагента"""
    contractor_tmc = get_object_or_404(ContractorTMC, pk=pk)
    if request.method == 'POST':
        contractor_tmc.delete()
        messages.success(request, 'Запись ТМЦ у контрагента успешно удалена.')
        return redirect('supply:contractor_tmc_list')
    
    context = {
        'contractor_tmc': contractor_tmc,
        'title': 'Удаление записи ТМЦ у контрагента'
    }
    return render(request, 'supply/contractor_tmc_confirm_delete.html', context)


# API endpoints
@login_required
@require_http_methods(["GET"])
def api_document_types(request):
    """API для получения типов документов"""
    document_types = DocumentType.objects.filter(is_active=True).values('id', 'name', 'code')
    return JsonResponse({'document_types': list(document_types)})


@login_required
@require_http_methods(["GET"])
def api_contractor_tmc(request):
    """API для получения ТМЦ у контрагента"""
    contractor_id = request.GET.get('contractor_id')
    if contractor_id:
        contractor_tmc = ContractorTMC.objects.filter(
            contractor_id=contractor_id, availability=True
        ).select_related('tmc').values(
            'id', 'tmc__id', 'tmc__name', 'tmc__code', 'tmc__unit', 
            'price', 'delivery_time'
        )
        return JsonResponse({'contractor_tmc': list(contractor_tmc)})
    return JsonResponse({'contractor_tmc': []})


