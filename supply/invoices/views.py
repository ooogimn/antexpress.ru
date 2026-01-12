from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from .models import Invoice, InvoiceItem, Payment, PaymentSchedule
from .forms import InvoiceForm, InvoiceItemForm, PaymentForm, PaymentScheduleForm, InvoiceFilterForm


@login_required
def invoice_list(request):
    """Список счетов"""
    form = InvoiceFilterForm(request.GET)
    invoice_list = Invoice.objects.select_related('contractor').all()
    
    if form.is_valid():
        if form.cleaned_data.get('status'):
            invoice_list = invoice_list.filter(status=form.cleaned_data['status'])
        if form.cleaned_data.get('invoice_date_from'):
            invoice_list = invoice_list.filter(invoice_date__gte=form.cleaned_data['invoice_date_from'])
        if form.cleaned_data.get('invoice_date_to'):
            invoice_list = invoice_list.filter(invoice_date__lte=form.cleaned_data['invoice_date_to'])
        if form.cleaned_data.get('contractor'):
            invoice_list = invoice_list.filter(contractor=form.cleaned_data['contractor'])
        if form.cleaned_data.get('search'):
            search = form.cleaned_data['search']
            invoice_list = invoice_list.filter(
                Q(number__icontains=search) | Q(notes__icontains=search)
            )
    
    invoice_list = invoice_list.order_by('-invoice_date', '-created_at')
    
    paginator = Paginator(invoice_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'form': form,
        'title': 'Список счетов'
    }
    return render(request, 'supply/invoices/invoice_list.html', context)


@login_required
def invoice_detail(request, pk):
    """Детальная информация о счете"""
    invoice = get_object_or_404(Invoice, pk=pk)
    items = invoice.items.select_related('tmc').all()
    payments = invoice.payments.all()
    
    context = {
        'invoice': invoice,
        'items': items,
        'payments': payments,
        'title': f'Счет {invoice.number}'
    }
    return render(request, 'supply/invoices/invoice_detail.html', context)


@login_required
def invoice_create(request):
    """Создание счета"""
    if request.method == 'POST':
        form = InvoiceForm(request.POST, user=request.user)
        if form.is_valid():
            invoice = form.save(commit=False)
            invoice.created_by = request.user
            invoice.save()
            messages.success(request, 'Счет успешно создан.')
            return redirect('supply:invoices:invoice_detail', pk=invoice.pk)
    else:
        form = InvoiceForm(user=request.user)
    
    context = {
        'form': form,
        'title': 'Создание счета'
    }
    return render(request, 'supply/invoices/invoice_form.html', context)


@login_required
def invoice_edit(request, pk):
    """Редактирование счета"""
    invoice = get_object_or_404(Invoice, pk=pk)
    if request.method == 'POST':
        form = InvoiceForm(request.POST, instance=invoice, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Счет успешно обновлен.')
            return redirect('supply:invoices:invoice_detail', pk=invoice.pk)
    else:
        form = InvoiceForm(instance=invoice, user=request.user)
    
    context = {
        'form': form,
        'invoice': invoice,
        'title': f'Редактирование счета {invoice.number}'
    }
    return render(request, 'supply/invoices/invoice_form.html', context)


@login_required
def invoice_delete(request, pk):
    """Удаление счета"""
    invoice = get_object_or_404(Invoice, pk=pk)
    if request.method == 'POST':
        invoice.delete()
        messages.success(request, 'Счет успешно удален.')
        return redirect('supply:invoices:invoice_list')
    
    context = {
        'invoice': invoice,
        'title': 'Удаление счета'
    }
    return render(request, 'supply/invoices/invoice_confirm_delete.html', context)


@login_required
def payment_list(request):
    """Список платежей"""
    payments = Payment.objects.select_related('invoice', 'invoice__contractor').order_by('-payment_date')
    
    paginator = Paginator(payments, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Список платежей'
    }
    return render(request, 'supply/invoices/payment_list.html', context)


@login_required
def payment_create(request):
    """Создание платежа"""
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.created_by = request.user
            payment.save()
            messages.success(request, 'Платеж успешно создан.')
            return redirect('supply:invoices:payment_list')
    else:
        form = PaymentForm()
    
    context = {
        'form': form,
        'title': 'Создание платежа'
    }
    return render(request, 'supply/invoices/payment_form.html', context)


@login_required
def payment_edit(request, pk):
    """Редактирование платежа"""
    payment = get_object_or_404(Payment, pk=pk)
    if request.method == 'POST':
        form = PaymentForm(request.POST, instance=payment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Платеж успешно обновлен.')
            return redirect('supply:invoices:payment_list')
    else:
        form = PaymentForm(instance=payment)
    
    context = {
        'form': form,
        'payment': payment,
        'title': f'Редактирование платежа'
    }
    return render(request, 'supply/invoices/payment_form.html', context)


@login_required
def payment_schedule_list(request):
    """Список графиков платежей"""
    schedules = PaymentSchedule.objects.select_related('invoice').order_by('due_date')
    
    paginator = Paginator(schedules, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'График платежей'
    }
    return render(request, 'supply/invoices/payment_schedule_list.html', context)


@login_required
def payment_schedule_create(request):
    """Создание графика платежей"""
    if request.method == 'POST':
        form = PaymentScheduleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'График платежей успешно создан.')
            return redirect('supply:invoices:payment_schedule_list')
    else:
        form = PaymentScheduleForm()
    
    context = {
        'form': form,
        'title': 'Создание графика платежей'
    }
    return render(request, 'supply/invoices/payment_schedule_form.html', context)
