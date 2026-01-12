from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from .models import Report, Dashboard, DashboardWidget, ReportSchedule, ReportExecution
from .forms import ReportForm, DashboardForm, DashboardWidgetForm, ReportScheduleForm, ReportFilterForm


@login_required
def report_list(request):
    """Список отчетов"""
    form = ReportFilterForm(request.GET)
    report_list = Report.objects.select_related('created_by').all()
    
    if form.is_valid():
        if form.cleaned_data.get('report_type'):
            report_list = report_list.filter(report_type=form.cleaned_data['report_type'])
        if form.cleaned_data.get('status'):
            report_list = report_list.filter(status=form.cleaned_data['status'])
        if form.cleaned_data.get('created_at_from'):
            report_list = report_list.filter(created_at__gte=form.cleaned_data['created_at_from'])
        if form.cleaned_data.get('created_at_to'):
            report_list = report_list.filter(created_at__lte=form.cleaned_data['created_at_to'])
        if form.cleaned_data.get('search'):
            search = form.cleaned_data['search']
            report_list = report_list.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )
    
    report_list = report_list.order_by('-created_at')
    
    paginator = Paginator(report_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'form': form,
        'title': 'Список отчетов'
    }
    return render(request, 'supply/reporting/report_list.html', context)


@login_required
def report_detail(request, pk):
    """Детальная информация об отчете"""
    report = get_object_or_404(Report, pk=pk)
    executions = report.executions.order_by('-started_at')[:10]
    
    context = {
        'report': report,
        'executions': executions,
        'title': f'Отчет {report.name}'
    }
    return render(request, 'supply/reporting/report_detail.html', context)


@login_required
def report_create(request):
    """Создание отчета"""
    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.created_by = request.user
            report.save()
            messages.success(request, 'Отчет успешно создан.')
            return redirect('supply:reporting:report_detail', pk=report.pk)
    else:
        form = ReportForm()
    
    context = {
        'form': form,
        'title': 'Создание отчета'
    }
    return render(request, 'supply/reporting/report_form.html', context)


@login_required
def report_edit(request, pk):
    """Редактирование отчета"""
    report = get_object_or_404(Report, pk=pk)
    if request.method == 'POST':
        form = ReportForm(request.POST, instance=report)
        if form.is_valid():
            form.save()
            messages.success(request, 'Отчет успешно обновлен.')
            return redirect('supply:reporting:report_detail', pk=report.pk)
    else:
        form = ReportForm(instance=report)
    
    context = {
        'form': form,
        'report': report,
        'title': f'Редактирование отчета {report.name}'
    }
    return render(request, 'supply/reporting/report_form.html', context)


@login_required
def report_delete(request, pk):
    """Удаление отчета"""
    report = get_object_or_404(Report, pk=pk)
    if request.method == 'POST':
        report.delete()
        messages.success(request, 'Отчет успешно удален.')
        return redirect('supply:reporting:report_list')
    
    context = {
        'report': report,
        'title': 'Удаление отчета'
    }
    return render(request, 'supply/reporting/report_confirm_delete.html', context)


@login_required
def report_generate(request, pk):
    """Генерация отчета"""
    report = get_object_or_404(Report, pk=pk)
    
    if request.method == 'POST':
        # Создаем новое выполнение отчета
        execution = ReportExecution.objects.create(
            report=report,
            status='started'
        )
        
        # TODO: Здесь должна быть логика генерации отчета
        # Пока просто помечаем как завершенный
        execution.status = 'completed'
        execution.save()
        
        messages.success(request, 'Отчет успешно сгенерирован.')
        return redirect('supply:reporting:report_detail', pk=report.pk)
    
    context = {
        'report': report,
        'title': f'Генерация отчета {report.name}'
    }
    return render(request, 'supply/reporting/report_generate.html', context)


@login_required
def dashboard_list(request):
    """Список дашбордов"""
    dashboards = Dashboard.objects.filter(is_active=True).order_by('name')
    
    context = {
        'dashboards': dashboards,
        'title': 'Дашборды'
    }
    return render(request, 'supply/reporting/dashboard_list.html', context)


@login_required
def dashboard_detail(request, pk):
    """Детальная информация о дашборде"""
    dashboard = get_object_or_404(Dashboard, pk=pk)
    widgets = dashboard.widgets.filter(is_active=True).order_by('position')
    
    context = {
        'dashboard': dashboard,
        'widgets': widgets,
        'title': f'Дашборд {dashboard.name}'
    }
    return render(request, 'supply/reporting/dashboard_detail.html', context)


@login_required
def dashboard_create(request):
    """Создание дашборда"""
    if request.method == 'POST':
        form = DashboardForm(request.POST)
        if form.is_valid():
            dashboard = form.save(commit=False)
            dashboard.created_by = request.user
            dashboard.save()
            messages.success(request, 'Дашборд успешно создан.')
            return redirect('supply:reporting:dashboard_detail', pk=dashboard.pk)
    else:
        form = DashboardForm()
    
    context = {
        'form': form,
        'title': 'Создание дашборда'
    }
    return render(request, 'supply/reporting/dashboard_form.html', context)


@login_required
def dashboard_edit(request, pk):
    """Редактирование дашборда"""
    dashboard = get_object_or_404(Dashboard, pk=pk)
    if request.method == 'POST':
        form = DashboardForm(request.POST, instance=dashboard)
        if form.is_valid():
            form.save()
            messages.success(request, 'Дашборд успешно обновлен.')
            return redirect('supply:reporting:dashboard_detail', pk=dashboard.pk)
    else:
        form = DashboardForm(instance=dashboard)
    
    context = {
        'form': form,
        'dashboard': dashboard,
        'title': f'Редактирование дашборда {dashboard.name}'
    }
    return render(request, 'supply/reporting/dashboard_form.html', context)


@login_required
def widget_create(request, dashboard_pk):
    """Создание виджета"""
    dashboard = get_object_or_404(Dashboard, pk=dashboard_pk)
    if request.method == 'POST':
        form = DashboardWidgetForm(request.POST)
        if form.is_valid():
            widget = form.save(commit=False)
            widget.dashboard = dashboard
            widget.save()
            messages.success(request, 'Виджет успешно создан.')
            return redirect('supply:reporting:dashboard_detail', pk=dashboard.pk)
    else:
        form = DashboardWidgetForm(initial={'dashboard': dashboard})
    
    context = {
        'form': form,
        'dashboard': dashboard,
        'title': f'Создание виджета для {dashboard.name}'
    }
    return render(request, 'supply/reporting/widget_form.html', context)


@login_required
def widget_edit(request, pk):
    """Редактирование виджета"""
    widget = get_object_or_404(DashboardWidget, pk=pk)
    if request.method == 'POST':
        form = DashboardWidgetForm(request.POST, instance=widget)
        if form.is_valid():
            form.save()
            messages.success(request, 'Виджет успешно обновлен.')
            return redirect('supply:reporting:dashboard_detail', pk=widget.dashboard.pk)
    else:
        form = DashboardWidgetForm(instance=widget)
    
    context = {
        'form': form,
        'widget': widget,
        'title': f'Редактирование виджета {widget.name}'
    }
    return render(request, 'supply/reporting/widget_form.html', context)


@login_required
def widget_delete(request, pk):
    """Удаление виджета"""
    widget = get_object_or_404(DashboardWidget, pk=pk)
    dashboard = widget.dashboard
    if request.method == 'POST':
        widget.delete()
        messages.success(request, 'Виджет успешно удален.')
        return redirect('supply:reporting:dashboard_detail', pk=dashboard.pk)
    
    context = {
        'widget': widget,
        'title': 'Удаление виджета'
    }
    return render(request, 'supply/reporting/widget_confirm_delete.html', context)


@login_required
def schedule_list(request):
    """Список расписаний отчетов"""
    schedules = ReportSchedule.objects.select_related('report').order_by('-created_at')
    
    paginator = Paginator(schedules, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Расписания отчетов'
    }
    return render(request, 'supply/reporting/schedule_list.html', context)


@login_required
def schedule_create(request):
    """Создание расписания отчета"""
    if request.method == 'POST':
        form = ReportScheduleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Расписание отчета успешно создано.')
            return redirect('supply:reporting:schedule_list')
    else:
        form = ReportScheduleForm()
    
    context = {
        'form': form,
        'title': 'Создание расписания отчета'
    }
    return render(request, 'supply/reporting/schedule_form.html', context)


@login_required
def schedule_edit(request, pk):
    """Редактирование расписания отчета"""
    schedule = get_object_or_404(ReportSchedule, pk=pk)
    if request.method == 'POST':
        form = ReportScheduleForm(request.POST, instance=schedule)
        if form.is_valid():
            form.save()
            messages.success(request, 'Расписание отчета успешно обновлено.')
            return redirect('supply:reporting:schedule_list')
    else:
        form = ReportScheduleForm(instance=schedule)
    
    context = {
        'form': form,
        'schedule': schedule,
        'title': f'Редактирование расписания {schedule.name}'
    }
    return render(request, 'supply/reporting/schedule_form.html', context)
