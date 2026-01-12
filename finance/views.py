from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.http import JsonResponse, HttpResponse
from django.db.models import Q, Sum, Count, F, Avg
from django.core.paginator import Paginator
from django.conf import settings
import os
import openpyxl
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
import xlrd
from xlrd import open_workbook as xlrd_open_workbook
from .models import *
from participants.models import Organization
from production.models import СМР, WorkOrder


@login_required
def finance_dashboard(request):
    """Дашборд финансового модуля"""
    # Статистика бюджетов
    total_budgets = Budget.objects.count()
    total_budget_amount = Budget.objects.aggregate(total=Sum('total_amount'))['total'] or 0
    total_spent_amount = Budget.objects.aggregate(total=Sum('spent_amount'))['total'] or 0
    total_remaining_amount = total_budget_amount - total_spent_amount
    
    # Средний процент использования бюджета
    if total_budget_amount > 0:
        avg_budget_usage = (total_spent_amount / total_budget_amount) * 100
        remaining_percentage = 100 - avg_budget_usage
    else:
        avg_budget_usage = 0
        remaining_percentage = 0
    
    # Статистика счетов
    total_invoices = Invoice.objects.count()
    paid_invoices = Invoice.objects.filter(status='paid').count()
    overdue_invoices = Invoice.objects.filter(status='overdue').count()
    total_invoice_amount = Invoice.objects.aggregate(total=Sum('total_amount'))['total'] or 0
    paid_invoice_amount = Invoice.objects.filter(status='paid').aggregate(total=Sum('total_amount'))['total'] or 0
    
    # Статистика платежей
    total_payments = Payment.objects.count()
    incoming_payments = Payment.objects.filter(payment_type='incoming').count()
    outgoing_payments = Payment.objects.filter(payment_type='outgoing').count()
    total_payment_amount = Payment.objects.aggregate(total=Sum('amount'))['total'] or 0
    
    # Статистика расходов
    total_expenses = Expense.objects.count()
    total_expense_amount = Expense.objects.aggregate(total=Sum('amount'))['total'] or 0
    
    # Расходы по категориям
    expenses_by_category = Expense.objects.values('category').annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('-total')[:5]
    
    # Статистика документов КС
    total_ks_documents = KSDocument.objects.count()
    approved_ks_documents = KSDocument.objects.filter(status='approved').count()
    pending_ks_documents = KSDocument.objects.filter(status__in=['draft', 'submitted']).count()
    total_ks_contract_amount = KSDocument.objects.aggregate(total=Sum('contract_amount'))['total'] or 0
    total_ks_completed_amount = KSDocument.objects.aggregate(total=Sum('completed_amount'))['total'] or 0
    
    # Последние записи
    recent_budgets = Budget.objects.order_by('-created_at')[:5]
    recent_invoices = Invoice.objects.order_by('-issue_date')[:5]
    recent_payments = Payment.objects.order_by('-payment_date')[:5]
    recent_expenses = Expense.objects.order_by('-expense_date')[:5]
    recent_ks_documents = KSDocument.objects.order_by('-preparation_date')[:5]
    
    # Проекты с наибольшими расходами
    top_expense_projects = Expense.objects.values('project__name').annotate(
        total=Sum('amount')
    ).order_by('-total')[:5]
    
    context = {
        # Бюджеты
        'total_budgets': total_budgets,
        'total_budget_amount': total_budget_amount,
        'total_spent_amount': total_spent_amount,
        'total_remaining_amount': total_remaining_amount,
        'avg_budget_usage': round(avg_budget_usage, 1),
        'remaining_percentage': round(remaining_percentage, 1),
        
        # Счета
        'total_invoices': total_invoices,
        'paid_invoices': paid_invoices,
        'overdue_invoices': overdue_invoices,
        'total_invoice_amount': total_invoice_amount,
        'paid_invoice_amount': paid_invoice_amount,
        
        # Платежи
        'total_payments': total_payments,
        'incoming_payments': incoming_payments,
        'outgoing_payments': outgoing_payments,
        'total_payment_amount': total_payment_amount,
        
        # Расходы
        'total_expenses': total_expenses,
        'total_expense_amount': total_expense_amount,
        'expenses_by_category': expenses_by_category,
        
        # Документы КС
        'total_ks_documents': total_ks_documents,
        'approved_ks_documents': approved_ks_documents,
        'pending_ks_documents': pending_ks_documents,
        'total_ks_contract_amount': total_ks_contract_amount,
        'total_ks_completed_amount': total_ks_completed_amount,
        
        # Последние записи
        'recent_budgets': recent_budgets,
        'recent_invoices': recent_invoices,
        'recent_payments': recent_payments,
        'recent_expenses': recent_expenses,
        'recent_ks_documents': recent_ks_documents,
        'top_expense_projects': top_expense_projects,
        
        'title': 'Финансы'
    }
    return render(request, 'finance/dashboard.html', context)


# ==================== БЮДЖЕТЫ (CRUD) ====================

@login_required
def budget_list(request):
    """Список бюджетов"""
    budgets = Budget.objects.all()
    
    # Фильтрация
    project_filter = request.GET.get('project')
    if project_filter:
        budgets = budgets.filter(project_id=project_filter)
    
    # Поиск
    search = request.GET.get('search')
    if search:
        budgets = budgets.filter(
            Q(name__icontains=search) | 
            Q(project__name__icontains=search) | 
            Q(description__icontains=search)
        )
    
    paginator = Paginator(budgets, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Список бюджетов'
    }
    return render(request, 'finance/budget_list.html', context)


@login_required
def budget_create(request):
    """Создание нового бюджета"""
    if request.method == 'POST':
        try:
            # Получаем данные из формы
            project_id = request.POST.get('project')
            name = request.POST.get('name')
            description = request.POST.get('description')
            total_amount = request.POST.get('total_amount')
            
            # Валидация
            if not all([name, total_amount]):
                messages.error(request, 'Пожалуйста, заполните все обязательные поля')
                return redirect('finance:budget_create')
            
            # Создаем бюджет
            budget = Budget.objects.create(
                project_id=project_id if project_id else None,
                name=name,
                description=description,
                total_amount=total_amount,
                created_by=request.user
            )
            
            messages.success(request, f'Бюджет "{budget.name}" успешно создан')
            return redirect('finance:budget_detail', pk=budget.pk)
            
        except Exception as e:
            messages.error(request, f'Ошибка при создании бюджета: {str(e)}')
            return redirect('finance:budget_create')
    
    # GET запрос - показываем форму
    projects = СМР.objects.all()
    
    context = {
        'projects': projects,
        'title': 'Создание бюджета'
    }
    return render(request, 'finance/budget_form.html', context)


@login_required
def budget_detail(request, pk):
    """Детальная информация о бюджете"""
    budget = get_object_or_404(Budget, pk=pk)
    
    # Статистика по проекту
    project_expenses = Expense.objects.filter(project=budget.project)
    total_project_expenses = project_expenses.aggregate(total=Sum('amount'))['total'] or 0
    
    # Расходы по категориям
    expenses_by_category = project_expenses.values('category').annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('-total')
    
    context = {
        'budget': budget,
        'total_project_expenses': total_project_expenses,
        'expenses_by_category': expenses_by_category,
        'title': f'Бюджет: {budget.name}'
    }
    return render(request, 'finance/budget_detail.html', context)


@login_required
def budget_update(request, pk):
    """Редактирование бюджета"""
    budget = get_object_or_404(Budget, pk=pk)
    
    if request.method == 'POST':
        try:
            # Получаем данные из формы
            project_id = request.POST.get('project')
            name = request.POST.get('name')
            description = request.POST.get('description')
            total_amount = request.POST.get('total_amount')
            
            # Валидация
            if not all([name, total_amount]):
                messages.error(request, 'Пожалуйста, заполните все обязательные поля')
                return redirect('finance:budget_update', pk=pk)
            
            # Обновляем бюджет
            budget.project_id = project_id if project_id else None
            budget.name = name
            budget.description = description
            budget.total_amount = total_amount
            budget.save()
            
            messages.success(request, f'Бюджет "{budget.name}" успешно обновлен')
            return redirect('finance:budget_detail', pk=budget.pk)
            
        except Exception as e:
            messages.error(request, f'Ошибка при обновлении бюджета: {str(e)}')
            return redirect('finance:budget_update', pk=pk)
    
    # GET запрос - показываем форму
    projects = СМР.objects.all()
    
    context = {
        'budget': budget,
        'projects': projects,
        'title': f'Редактирование бюджета: {budget.name}'
    }
    return render(request, 'finance/budget_form.html', context)


@login_required
def budget_delete(request, pk):
    """Удаление бюджета"""
    budget = get_object_or_404(Budget, pk=pk)
    
    if request.method == 'POST':
        try:
            budget_name = budget.name
            budget.delete()
            messages.success(request, f'Бюджет "{budget_name}" успешно удален')
            return redirect('finance:budget_list')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении бюджета: {str(e)}')
            return redirect('finance:budget_detail', pk=pk)
    
    context = {
        'budget': budget,
        'title': f'Удаление бюджета: {budget.name}'
    }
    return render(request, 'finance/budget_confirm_delete.html', context)


# ==================== СЧЕТА (CRUD) ====================

@login_required
def invoice_list(request):
    """Список счетов"""
    invoices = Invoice.objects.all()
    
    # Фильтрация
    status_filter = request.GET.get('status')
    if status_filter:
        invoices = invoices.filter(status=status_filter)
    
    organization_filter = request.GET.get('organization')
    if organization_filter:
        invoices = invoices.filter(organization_id=organization_filter)
    
    # Поиск
    search = request.GET.get('search')
    if search:
        invoices = invoices.filter(
            Q(number__icontains=search) | 
            Q(organization__name__icontains=search) | 
            Q(project__name__icontains=search)
        )
    
    paginator = Paginator(invoices, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Список счетов'
    }
    return render(request, 'finance/invoice_list.html', context)


@login_required
def invoice_create(request):
    """Создание нового счета"""
    if request.method == 'POST':
        try:
            # Получаем данные из формы
            number = request.POST.get('number')
            organization_id = request.POST.get('organization')
            project_id = request.POST.get('project')
            work_order_id = request.POST.get('work_order')
            amount = request.POST.get('amount')
            tax_amount = request.POST.get('tax_amount', 0)
            total_amount = request.POST.get('total_amount')
            issue_date = request.POST.get('issue_date')
            due_date = request.POST.get('due_date')
            description = request.POST.get('description')
            notes = request.POST.get('notes')
            
            # Валидация
            if not all([number, organization_id, amount, total_amount, issue_date, due_date, description]):
                messages.error(request, 'Пожалуйста, заполните все обязательные поля')
                return redirect('finance:invoice_create')
            
            # Создаем счет
            invoice = Invoice.objects.create(
                number=number,
                organization_id=organization_id,
                project_id=project_id if project_id else None,
                work_order_id=work_order_id if work_order_id else None,
                amount=amount,
                tax_amount=tax_amount,
                total_amount=total_amount,
                issue_date=issue_date,
                due_date=due_date,
                description=description,
                notes=notes,
                created_by=request.user
            )
            
            messages.success(request, f'Счет "{invoice.number}" успешно создан')
            return redirect('finance:invoice_detail', pk=invoice.pk)
            
        except Exception as e:
            messages.error(request, f'Ошибка при создании счета: {str(e)}')
            return redirect('finance:invoice_create')
    
    # GET запрос - показываем форму
    organizations = Organization.objects.all()
    projects = СМР.objects.all()
    work_orders = WorkOrder.objects.all()
    
    context = {
        'organizations': organizations,
        'projects': projects,
        'work_orders': work_orders,
        'status_choices': Invoice.STATUS_CHOICES,
        'title': 'Создание счета'
    }
    return render(request, 'finance/invoice_form.html', context)


@login_required
def invoice_detail(request, pk):
    """Детальная информация о счете"""
    invoice = get_object_or_404(Invoice, pk=pk)
    
    # Платежи по счету
    payments = Payment.objects.filter(invoice=invoice)
    total_paid = payments.aggregate(total=Sum('amount'))['total'] or 0
    remaining_amount = invoice.total_amount - total_paid
    
    context = {
        'invoice': invoice,
        'payments': payments,
        'total_paid': total_paid,
        'remaining_amount': remaining_amount,
        'title': f'Счет: {invoice.number}'
    }
    return render(request, 'finance/invoice_detail.html', context)


@login_required
def invoice_update(request, pk):
    """Редактирование счета"""
    invoice = get_object_or_404(Invoice, pk=pk)
    
    if request.method == 'POST':
        try:
            # Получаем данные из формы
            number = request.POST.get('number')
            organization_id = request.POST.get('organization')
            project_id = request.POST.get('project')
            work_order_id = request.POST.get('work_order')
            amount = request.POST.get('amount')
            tax_amount = request.POST.get('tax_amount', 0)
            total_amount = request.POST.get('total_amount')
            issue_date = request.POST.get('issue_date')
            due_date = request.POST.get('due_date')
            description = request.POST.get('description')
            notes = request.POST.get('notes')
            status = request.POST.get('status')
            
            # Валидация
            if not all([number, organization_id, amount, total_amount, issue_date, due_date, description]):
                messages.error(request, 'Пожалуйста, заполните все обязательные поля')
                return redirect('finance:invoice_update', pk=pk)
            
            # Обновляем счет
            invoice.number = number
            invoice.organization_id = organization_id
            invoice.project_id = project_id if project_id else None
            invoice.work_order_id = work_order_id if work_order_id else None
            invoice.amount = amount
            invoice.tax_amount = tax_amount
            invoice.total_amount = total_amount
            invoice.issue_date = issue_date
            invoice.due_date = due_date
            invoice.description = description
            invoice.notes = notes
            invoice.status = status
            invoice.save()
            
            messages.success(request, f'Счет "{invoice.number}" успешно обновлен')
            return redirect('finance:invoice_detail', pk=invoice.pk)
            
        except Exception as e:
            messages.error(request, f'Ошибка при обновлении счета: {str(e)}')
            return redirect('finance:invoice_update', pk=pk)
    
    # GET запрос - показываем форму
    organizations = Organization.objects.all()
    projects = СМР.objects.all()
    work_orders = WorkOrder.objects.all()
    
    context = {
        'invoice': invoice,
        'organizations': organizations,
        'projects': projects,
        'work_orders': work_orders,
        'status_choices': Invoice.STATUS_CHOICES,
        'title': f'Редактирование счета: {invoice.number}'
    }
    return render(request, 'finance/invoice_form.html', context)


@login_required
def invoice_delete(request, pk):
    """Удаление счета"""
    invoice = get_object_or_404(Invoice, pk=pk)
    
    if request.method == 'POST':
        try:
            invoice_number = invoice.number
            invoice.delete()
            messages.success(request, f'Счет "{invoice_number}" успешно удален')
            return redirect('finance:invoice_list')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении счета: {str(e)}')
            return redirect('finance:invoice_detail', pk=pk)
    
    context = {
        'invoice': invoice,
        'status_choices': Invoice.STATUS_CHOICES,
        'title': f'Удаление счета: {invoice.number}'
    }
    return render(request, 'finance/invoice_confirm_delete.html', context)


# ==================== ПЛАТЕЖИ (CRUD) ====================

@login_required
def payment_list(request):
    """Список платежей"""
    payments = Payment.objects.all()
    
    # Фильтрация
    payment_type_filter = request.GET.get('payment_type')
    if payment_type_filter:
        payments = payments.filter(payment_type=payment_type_filter)
    
    payment_method_filter = request.GET.get('payment_method')
    if payment_method_filter:
        payments = payments.filter(payment_method=payment_method_filter)
    
    # Поиск
    search = request.GET.get('search')
    if search:
        payments = payments.filter(
            Q(description__icontains=search) | 
            Q(reference_number__icontains=search) |
            Q(invoice__number__icontains=search)
        )
    
    paginator = Paginator(payments, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Список платежей'
    }
    return render(request, 'finance/payment_list.html', context)


@login_required
def payment_create(request):
    """Создание нового платежа"""
    if request.method == 'POST':
        try:
            # Получаем данные из формы
            invoice_id = request.POST.get('invoice')
            payment_type = request.POST.get('payment_type')
            payment_method = request.POST.get('payment_method')
            amount = request.POST.get('amount')
            payment_date = request.POST.get('payment_date')
            description = request.POST.get('description')
            reference_number = request.POST.get('reference_number')
            notes = request.POST.get('notes')
            
            # Валидация
            if not all([payment_type, payment_method, amount, payment_date, description]):
                messages.error(request, 'Пожалуйста, заполните все обязательные поля')
                return redirect('finance:payment_create')
            
            # Создаем платеж
            payment = Payment.objects.create(
                invoice_id=invoice_id if invoice_id else None,
                payment_type=payment_type,
                payment_method=payment_method,
                amount=amount,
                payment_date=payment_date,
                description=description,
                reference_number=reference_number,
                notes=notes,
                created_by=request.user
            )
            
            messages.success(request, f'Платеж на сумму {payment.amount} успешно создан')
            return redirect('finance:payment_detail', pk=payment.pk)
            
        except Exception as e:
            messages.error(request, f'Ошибка при создании платежа: {str(e)}')
            return redirect('finance:payment_create')
    
    # GET запрос - показываем форму
    invoices = Invoice.objects.filter(status__in=['sent', 'overdue'])
    
    context = {
        'invoices': invoices,
        'payment_types': Payment.PAYMENT_TYPES,
        'payment_methods': Payment.PAYMENT_METHODS,
        'title': 'Создание платежа'
    }
    return render(request, 'finance/payment_form.html', context)


@login_required
def payment_detail(request, pk):
    """Детальная информация о платеже"""
    payment = get_object_or_404(Payment, pk=pk)
    
    context = {
        'payment': payment,
        'title': f'Платеж: {payment.payment_type} - {payment.amount}'
    }
    return render(request, 'finance/payment_detail.html', context)


@login_required
def payment_update(request, pk):
    """Редактирование платежа"""
    payment = get_object_or_404(Payment, pk=pk)
    
    if request.method == 'POST':
        try:
            # Получаем данные из формы
            invoice_id = request.POST.get('invoice')
            payment_type = request.POST.get('payment_type')
            payment_method = request.POST.get('payment_method')
            amount = request.POST.get('amount')
            payment_date = request.POST.get('payment_date')
            description = request.POST.get('description')
            reference_number = request.POST.get('reference_number')
            notes = request.POST.get('notes')
            
            # Валидация
            if not all([payment_type, payment_method, amount, payment_date, description]):
                messages.error(request, 'Пожалуйста, заполните все обязательные поля')
                return redirect('finance:payment_update', pk=pk)
            
            # Обновляем платеж
            payment.invoice_id = invoice_id if invoice_id else None
            payment.payment_type = payment_type
            payment.payment_method = payment_method
            payment.amount = amount
            payment.payment_date = payment_date
            payment.description = description
            payment.reference_number = reference_number
            payment.notes = notes
            payment.save()
            
            messages.success(request, f'Платеж успешно обновлен')
            return redirect('finance:payment_detail', pk=payment.pk)
            
        except Exception as e:
            messages.error(request, f'Ошибка при обновлении платежа: {str(e)}')
            return redirect('finance:payment_update', pk=pk)
    
    # GET запрос - показываем форму
    invoices = Invoice.objects.filter(status__in=['sent', 'overdue'])
    
    context = {
        'payment': payment,
        'invoices': invoices,
        'payment_types': Payment.PAYMENT_TYPES,
        'payment_methods': Payment.PAYMENT_METHODS,
        'title': f'Редактирование платежа'
    }
    return render(request, 'finance/payment_form.html', context)


@login_required
def payment_delete(request, pk):
    """Удаление платежа"""
    payment = get_object_or_404(Payment, pk=pk)
    
    if request.method == 'POST':
        try:
            payment_amount = payment.amount
            payment.delete()
            messages.success(request, f'Платеж на сумму {payment_amount} успешно удален')
            return redirect('finance:payment_list')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении платежа: {str(e)}')
            return redirect('finance:payment_detail', pk=pk)
    
    context = {
        'payment': payment,
        'payment_types': Payment.PAYMENT_TYPES,
        'payment_methods': Payment.PAYMENT_METHODS,
        'title': f'Удаление платежа на сумму {payment.amount}'
    }
    return render(request, 'finance/payment_confirm_delete.html', context)


# ==================== РАСХОДЫ (CRUD) ====================

@login_required
def expense_list(request):
    """Список расходов"""
    expenses = Expense.objects.all()
    
    # Фильтрация
    category_filter = request.GET.get('category')
    if category_filter:
        expenses = expenses.filter(category=category_filter)
    
    project_filter = request.GET.get('project')
    if project_filter:
        expenses = expenses.filter(project_id=project_filter)
    
    # Поиск
    search = request.GET.get('search')
    if search:
        expenses = expenses.filter(
            Q(description__icontains=search) | 
            Q(receipt_number__icontains=search) |
            Q(project__name__icontains=search)
        )
    
    paginator = Paginator(expenses, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Список расходов'
    }
    return render(request, 'finance/expense_list.html', context)


@login_required
def expense_create(request):
    """Создание нового расхода"""
    if request.method == 'POST':
        try:
            # Получаем данные из формы
            project_id = request.POST.get('project')
            work_order_id = request.POST.get('work_order')
            category = request.POST.get('category')
            description = request.POST.get('description')
            amount = request.POST.get('amount')
            expense_date = request.POST.get('expense_date')
            receipt_number = request.POST.get('receipt_number')
            notes = request.POST.get('notes')
            
            # Валидация обязательных полей
            if not all([category, description, amount, expense_date]):
                messages.error(request, 'Пожалуйста, заполните все обязательные поля')
                return redirect('finance:expense_create')
            
            # Создаем расход
            expense = Expense.objects.create(
                project_id=project_id if project_id else None,
                work_order_id=work_order_id if work_order_id else None,
                category=category,
                description=description,
                amount=amount,
                expense_date=expense_date,
                receipt_number=receipt_number,
                notes=notes,
                created_by=request.user
            )
            
            messages.success(request, f'Расход на сумму {amount} успешно создан')
            return redirect('finance:expense_detail', pk=expense.pk)
            
        except Exception as e:
            messages.error(request, f'Ошибка при создании расхода: {str(e)}')
            return redirect('finance:expense_create')
    
    # GET запрос - показываем форму
    projects = СМР.objects.all()
    work_orders = WorkOrder.objects.all()
    
    context = {
        'projects': projects,
        'work_orders': work_orders,
        'expense_categories': Expense.EXPENSE_CATEGORIES,
        'title': 'Создание расхода'
    }
    return render(request, 'finance/expense_form.html', context)


@login_required
def expense_detail(request, pk):
    """Детальная информация о расходе"""
    expense = get_object_or_404(Expense, pk=pk)
    
    context = {
        'expense': expense,
        'title': f'Расход: {expense.category} - {expense.amount}'
    }
    return render(request, 'finance/expense_detail.html', context)


@login_required
def expense_update(request, pk):
    """Редактирование расхода"""
    expense = get_object_or_404(Expense, pk=pk)
    
    if request.method == 'POST':
        try:
            # Получаем данные из формы
            project_id = request.POST.get('project')
            work_order_id = request.POST.get('work_order')
            category = request.POST.get('category')
            description = request.POST.get('description')
            amount = request.POST.get('amount')
            expense_date = request.POST.get('expense_date')
            receipt_number = request.POST.get('receipt_number')
            notes = request.POST.get('notes')
            
            # Валидация обязательных полей
            if not all([category, description, amount, expense_date]):
                messages.error(request, 'Пожалуйста, заполните все обязательные поля')
                return redirect('finance:expense_update', pk=pk)
            
            # Обновляем расход
            expense.project_id = project_id if project_id else None
            expense.work_order_id = work_order_id if work_order_id else None
            expense.category = category
            expense.description = description
            expense.amount = amount
            expense.expense_date = expense_date
            expense.receipt_number = receipt_number
            expense.notes = notes
            expense.save()
            
            messages.success(request, f'Расход успешно обновлен')
            return redirect('finance:expense_detail', pk=expense.pk)
            
        except Exception as e:
            messages.error(request, f'Ошибка при обновлении расхода: {str(e)}')
            return redirect('finance:expense_update', pk=pk)
    
    # GET запрос - показываем форму
    projects = СМР.objects.all()
    work_orders = WorkOrder.objects.all()
    
    context = {
        'expense': expense,
        'projects': projects,
        'work_orders': work_orders,
        'expense_categories': Expense.EXPENSE_CATEGORIES,
        'title': f'Редактирование расхода: {expense.category} - {expense.amount}'
    }
    return render(request, 'finance/expense_form.html', context)


@login_required
def expense_delete(request, pk):
    """Удаление расхода"""
    expense = get_object_or_404(Expense, pk=pk)
    
    if request.method == 'POST':
        try:
            expense_amount = expense.amount
            expense.delete()
            messages.success(request, f'Расход на сумму {expense_amount} успешно удален')
            return redirect('finance:expense_list')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении расхода: {str(e)}')
            return redirect('finance:expense_detail', pk=pk)
    
    context = {
        'expense': expense,
        'expense_categories': Expense.EXPENSE_CATEGORIES,
        'title': f'Удаление расхода на сумму {expense.amount}'
    }
    return render(request, 'finance/expense_confirm_delete.html', context)


# ==================== ДОКУМЕНТЫ КС (CRUD) ====================

@login_required
def ks_document_list(request):
    """Список документов КС"""
    documents = KSDocument.objects.all()
    
    # Фильтрация
    document_type_filter = request.GET.get('document_type')
    if document_type_filter:
        documents = documents.filter(document_type=document_type_filter)
    
    status_filter = request.GET.get('status')
    if status_filter:
        documents = documents.filter(status=status_filter)
    
    project_filter = request.GET.get('project')
    if project_filter:
        documents = documents.filter(project_id=project_filter)
    
    # Поиск
    search = request.GET.get('search')
    if search:
        documents = documents.filter(
            Q(number__icontains=search) | 
            Q(description__icontains=search) |
            Q(project__name__icontains=search) |
            Q(organization__name__icontains=search)
        )
    
    paginator = Paginator(documents, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'document_types': KSDocument.DOCUMENT_TYPES,
        'status_choices': KSDocument.STATUS_CHOICES,
        'title': 'Список документов КС'
    }
    return render(request, 'finance/ks_document_list.html', context)


@login_required
def ks_document_create(request):
    """Создание нового документа КС"""
    print(f"DEBUG: Метод запроса: {request.method}")
    print(f"DEBUG: POST данные: {request.POST}")
    
    if request.method == 'POST':
        try:
            # Получаем данные из формы
            document_type = request.POST.get('document_type')
            number = request.POST.get('number')
            project_id = request.POST.get('project')
            work_order_id = request.POST.get('work_order')
            organization_id = request.POST.get('organization')
            contract_id = request.POST.get('contract')
            contract_amount = request.POST.get('contract_amount')
            completed_amount = request.POST.get('completed_amount')
            tax_amount = request.POST.get('tax_amount')
            total_amount = request.POST.get('total_amount')
            preparation_date = request.POST.get('preparation_date')
            submission_date = request.POST.get('submission_date')
            approval_date = request.POST.get('approval_date')
            status = request.POST.get('status')
            description = request.POST.get('description')
            scope_of_work = request.POST.get('scope_of_work')
            notes = request.POST.get('notes')
            
            # Валидация обязательных полей
            if not all([document_type, number, project_id, organization_id, contract_amount, 
                       completed_amount, total_amount, preparation_date, description]):
                messages.error(request, 'Пожалуйста, заполните все обязательные поля')
                return redirect('finance:ks_document_create')
            
            # Создаем документ КС
            document = KSDocument.objects.create(
                document_type=document_type,
                number=number,
                project_id=project_id,
                work_order_id=work_order_id if work_order_id else None,
                organization_id=organization_id,
                contract_id=contract_id if contract_id else None,
                contract_amount=contract_amount,
                completed_amount=completed_amount,
                tax_amount=tax_amount or 0,
                total_amount=total_amount,
                preparation_date=preparation_date,
                submission_date=submission_date if submission_date else None,
                approval_date=approval_date if approval_date else None,
                status=status or 'draft',
                description=description,
                scope_of_work=scope_of_work,
                notes=notes,
                created_by=request.user
            )
            
            messages.success(request, f'Документ {document.get_document_type_display()} №{number} успешно создан')
            return redirect('finance:ks_document_detail', pk=document.pk)
            
        except Exception as e:
            messages.error(request, f'Ошибка при создании документа КС: {str(e)}')
            return redirect('finance:ks_document_create')
    
    # GET запрос - показываем форму
    projects = СМР.objects.all()
    work_orders = WorkOrder.objects.all()
    organizations = Organization.objects.all()
    
    # Получаем договоры из приложения юристов
    try:
        from lawyers.models import Contract
        contracts = Contract.objects.filter(status='active').order_by('-created_at')
    except ImportError:
        contracts = []
    
    context = {
        'projects': projects,
        'work_orders': work_orders,
        'organizations': organizations,
        'contracts': contracts,
        'document_types': KSDocument.DOCUMENT_TYPES,
        'status_choices': KSDocument.STATUS_CHOICES,
        'title': 'Создание документа КС'
    }
    print(f"DEBUG: Контекст: {context}")
    return render(request, 'finance/ks_document_form.html', context)


@login_required
def ks_document_detail(request, pk):
    """Детальная информация о документе КС"""
    document = get_object_or_404(KSDocument, pk=pk)
    
    context = {
        'document': document,
        'title': f'{document.get_document_type_display()} №{document.number}'
    }
    return render(request, 'finance/ks_document_detail.html', context)


@login_required
def ks_document_update(request, pk):
    """Редактирование документа КС"""
    document = get_object_or_404(KSDocument, pk=pk)
    
    if request.method == 'POST':
        try:
            # Получаем данные из формы
            document_type = request.POST.get('document_type')
            number = request.POST.get('number')
            project_id = request.POST.get('project')
            work_order_id = request.POST.get('work_order')
            organization_id = request.POST.get('organization')
            contract_id = request.POST.get('contract')
            contract_amount = request.POST.get('contract_amount')
            completed_amount = request.POST.get('completed_amount')
            tax_amount = request.POST.get('tax_amount')
            total_amount = request.POST.get('total_amount')
            preparation_date = request.POST.get('preparation_date')
            submission_date = request.POST.get('submission_date')
            approval_date = request.POST.get('approval_date')
            status = request.POST.get('status')
            description = request.POST.get('description')
            scope_of_work = request.POST.get('scope_of_work')
            notes = request.POST.get('notes')
            
            # Валидация обязательных полей
            if not all([document_type, number, project_id, organization_id, contract_amount, 
                       completed_amount, total_amount, preparation_date, description]):
                messages.error(request, 'Пожалуйста, заполните все обязательные поля')
                return redirect('finance:ks_document_update', pk=pk)
            
            # Обновляем документ КС
            document.document_type = document_type
            document.number = number
            document.project_id = project_id
            document.work_order_id = work_order_id if work_order_id else None
            document.organization_id = organization_id
            document.contract_id = contract_id if contract_id else None
            document.contract_amount = contract_amount
            document.completed_amount = completed_amount
            document.tax_amount = tax_amount or 0
            document.total_amount = total_amount
            document.preparation_date = preparation_date
            document.submission_date = submission_date if submission_date else None
            document.approval_date = approval_date if approval_date else None
            document.status = status
            document.description = description
            document.scope_of_work = scope_of_work
            document.notes = notes
            document.save()
            
            messages.success(request, f'Документ КС успешно обновлен')
            return redirect('finance:ks_document_detail', pk=document.pk)
            
        except Exception as e:
            messages.error(request, f'Ошибка при обновлении документа КС: {str(e)}')
            return redirect('finance:ks_document_update', pk=pk)
    
    # GET запрос - показываем форму
    projects = СМР.objects.all()
    work_orders = WorkOrder.objects.all()
    organizations = Organization.objects.all()
    
    # Получаем договоры из приложения юристов
    try:
        from lawyers.models import Contract
        contracts = Contract.objects.filter(status='active').order_by('-created_at')
    except ImportError:
        contracts = []
    
    context = {
        'document': document,
        'projects': projects,
        'work_orders': work_orders,
        'organizations': organizations,
        'contracts': contracts,
        'document_types': KSDocument.DOCUMENT_TYPES,
        'status_choices': KSDocument.STATUS_CHOICES,
        'title': f'Редактирование {document.get_document_type_display()} №{document.number}'
    }
    return render(request, 'finance/ks_document_form.html', context)


@login_required
def ks_document_delete(request, pk):
    """Удаление документа КС"""
    document = get_object_or_404(KSDocument, pk=pk)
    
    if request.method == 'POST':
        try:
            document_number = document.number
            document_type = document.get_document_type_display()
            document.delete()
            messages.success(request, f'Документ {document_type} №{document_number} успешно удален')
            return redirect('finance:ks_document_list')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении документа КС: {str(e)}')
            return redirect('finance:ks_document_detail', pk=pk)
    
    context = {
        'document': document,
        'document_types': KSDocument.DOCUMENT_TYPES,
        'status_choices': KSDocument.STATUS_CHOICES,
        'title': f'Удаление {document.get_document_type_display()} №{document.number}'
    }
    return render(request, 'finance/ks_document_confirm_delete.html', context)


@login_required
def get_contract_data(request, contract_id):
    """AJAX endpoint для получения данных договора"""
    try:
        from lawyers.models import Contract
        contract = Contract.objects.get(id=contract_id)
        
        data = {
            'success': True,
            'contract': {
                'id': contract.id,
                'contract_number': contract.contract_number,
                'title': contract.title,
                'amount': str(contract.amount) if contract.amount else '0.00',
                'counterparty': contract.counterparty,
                'start_date': contract.start_date.strftime('%Y-%m-%d') if contract.start_date else None,
                'end_date': contract.end_date.strftime('%Y-%m-%d') if contract.end_date else None,
                'tax_rate': str(contract.tax_rate) if contract.tax_rate else '0.00',
                'currency': contract.currency,
            }
        }
        
        # Если у договора есть связанный СМР, добавляем его данные
        if contract.smr:
            data['contract']['smr'] = {
                'id': contract.smr.id,
                'name': contract.smr.name,
            }
        
        # Ищем организацию по названию counterparty
        try:
            from participants.models import Organization
            # Ищем организацию по названию (точное совпадение или частичное)
            organizations = Organization.objects.filter(
                Q(name__icontains=contract.counterparty) | 
                Q(name__iexact=contract.counterparty)
            )
            if organizations.exists():
                org = organizations.first()
                data['contract']['organization'] = {
                    'id': org.id,
                    'name': org.name,
                }
        except Exception as e:
            # Если не удалось найти организацию, не добавляем её
            pass
        
        return JsonResponse(data)
        
    except Contract.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Договор не найден'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Ошибка при получении данных договора: {str(e)}'
        }, status=500)


@login_required
def ks_document_export_excel(request, pk):
    """Экспорт документа КС в Excel на основе шаблона"""
    try:
        document = get_object_or_404(KSDocument, pk=pk)
        
        # Путь к шаблону Excel
        template_path = os.path.join(settings.MEDIA_ROOT, 'АРХИВ', 'ks_2.xls')
        
        if not os.path.exists(template_path):
            messages.error(request, 'Шаблон Excel не найден. Обратитесь к администратору.')
            return redirect('finance:ks_document_detail', pk=pk)
        
        # Загружаем шаблон в зависимости от формата
        if template_path.endswith('.xls'):
            # Для .xls файлов используем xlrd
            xlrd_workbook = xlrd_open_workbook(template_path)
            xlrd_sheet = xlrd_workbook.sheet_by_index(0)
            
            # Создаем новый .xlsx файл
            workbook = openpyxl.Workbook()
            worksheet = workbook.active
            
            # Копируем данные из .xls в .xlsx
            for row_idx in range(xlrd_sheet.nrows):
                for col_idx in range(xlrd_sheet.ncols):
                    cell_value = xlrd_sheet.cell_value(row_idx, col_idx)
                    worksheet.cell(row=row_idx + 1, column=col_idx + 1, value=cell_value)
        else:
            # Для .xlsx файлов используем openpyxl
            workbook = load_workbook(template_path)
            worksheet = workbook.active
        
        # Заполняем данные документа КС
        # Поиск и заполнение ключевых полей по содержимому ячеек
        
        # Ищем ячейки с ключевыми словами и заполняем их
        filled_cells = 0
        for row in range(1, worksheet.max_row + 1):
            for col in range(1, worksheet.max_column + 1):
                cell_value = worksheet.cell(row=row, column=col).value
                if cell_value:
                    cell_str = str(cell_value).lower()
                    
                    # Заполняем номер документа
                    if '№' in cell_str or 'номер' in cell_str:
                        worksheet.cell(row=row, column=col, value=f"№{document.number}")
                        filled_cells += 1
                    
                    # Заполняем название СМР
                    elif 'смр' in cell_str or 'проект' in cell_str:
                        worksheet.cell(row=row, column=col, value=document.project.name)
                        filled_cells += 1
                    
                    # Заполняем подрядчика
                    elif 'подрядчик' in cell_str or 'организация' in cell_str:
                        worksheet.cell(row=row, column=col, value=document.organization.name)
                        filled_cells += 1
                    
                    # Заполняем сумму по договору
                    elif 'сумма' in cell_str and 'договор' in cell_str:
                        worksheet.cell(row=row, column=col, value=float(document.contract_amount))
                        filled_cells += 1
                    
                    # Заполняем сумму выполненных работ
                    elif 'выполнено' in cell_str and 'работ' in cell_str:
                        worksheet.cell(row=row, column=col, value=float(document.completed_amount))
                        filled_cells += 1
                    
                    # Заполняем НДС
                    elif 'ндс' in cell_str:
                        worksheet.cell(row=row, column=col, value=float(document.tax_amount))
                        filled_cells += 1
                    
                    # Заполняем итоговую сумму
                    elif 'итого' in cell_str or 'всего' in cell_str:
                        worksheet.cell(row=row, column=col, value=float(document.total_amount))
                        filled_cells += 1
                    
                    # Заполняем дату составления
                    elif 'дата' in cell_str and 'составления' in cell_str:
                        worksheet.cell(row=row, column=col, value=document.preparation_date.strftime('%d.%m.%Y'))
                        filled_cells += 1
                    
                    # Заполняем описание работ
                    elif 'описание' in cell_str and 'работ' in cell_str:
                        worksheet.cell(row=row, column=col, value=document.description)
                        filled_cells += 1
                    
                    # Заполняем объем работ
                    elif 'объем' in cell_str and 'работ' in cell_str:
                        if document.scope_of_work:
                            worksheet.cell(row=row, column=col, value=document.scope_of_work)
                            filled_cells += 1
        
        # Логируем количество заполненных ячеек
        print(f"Заполнено {filled_cells} ячеек в шаблоне КС")
        
        # Генерируем имя файла для скачивания
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{document.get_document_type_short()}_{document.number}_{timestamp}.xlsx"
        
        # Создаем HTTP ответ с файлом
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        # Сохраняем в response
        workbook.save(response)
        
        return response
        
    except Exception as e:
        messages.error(request, f'Ошибка при экспорте в Excel: {str(e)}')
        return redirect('finance:ks_document_detail', pk=pk)


@login_required
def test_export(request):
    """Тестовая функция для проверки экспорта"""
    try:
        # Получаем первый документ КС
        document = KSDocument.objects.first()
        if not document:
            return HttpResponse('Документы КС не найдены')
        
        # Проверяем наличие шаблона
        template_path = os.path.join(settings.MEDIA_ROOT, 'АРХИВ', 'ks_2.xls')
        if not os.path.exists(template_path):
            return HttpResponse('Шаблон не найден')
        
        # Загружаем шаблон в зависимости от формата
        if template_path.endswith('.xls'):
            # Для .xls файлов используем xlrd
            xlrd_workbook = xlrd_open_workbook(template_path)
            xlrd_sheet = xlrd_workbook.sheet_by_index(0)
            
            # Создаем новый .xlsx файл
            workbook = openpyxl.Workbook()
            worksheet = workbook.active
            
            # Копируем данные из .xls в .xlsx
            for row_idx in range(xlrd_sheet.nrows):
                for col_idx in range(xlrd_sheet.ncols):
                    cell_value = xlrd_sheet.cell_value(row_idx, col_idx)
                    worksheet.cell(row=row_idx + 1, column=col_idx + 1, value=cell_value)
        else:
            # Для .xlsx файлов используем openpyxl
            workbook = load_workbook(template_path)
            worksheet = workbook.active
        
        # Простое заполнение
        worksheet['A1'] = f"Тест: {document.number}"
        worksheet['B1'] = document.project.name
        
        # Создаем ответ
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="test_export.xlsx"'
        
        workbook.save(response)
        return response
        
    except Exception as e:
        return HttpResponse(f'Ошибка: {str(e)}')


@login_required
def debug_export(request):
    """Диагностическая страница для проверки экспорта КС"""
    try:
        # Получаем документы КС
        ks_documents = KSDocument.objects.all()[:5]
        ks_documents_count = KSDocument.objects.count()
        
        # Проверяем наличие шаблона
        template_path = os.path.join(settings.MEDIA_ROOT, 'АРХИВ', 'ks_2.xls')
        template_exists = os.path.exists(template_path)
        template_size = os.path.getsize(template_path) if template_exists else 0
        
        context = {
            'ks_documents': ks_documents,
            'ks_documents_count': ks_documents_count,
            'template_exists': template_exists,
            'template_size': template_size,
            'title': 'Диагностика экспорта КС'
        }
        
        return render(request, 'finance/debug_export.html', context)
        
    except Exception as e:
        messages.error(request, f'Ошибка при загрузке диагностики: {str(e)}')
        return redirect('finance:dashboard')
