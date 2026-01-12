from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.core.paginator import Paginator
from datetime import datetime, date
import calendar

from production.models import СМР
from participants.models import ProjectParticipation, OrganizationProjectParticipation, TimeSheet, TimeSheetEntry, Employee, Organization
from .models import ProjectOverview


@login_required
def projects_list(request):
    """Список всех проектов СМР с участниками"""
    # Получаем все проекты с предварительной загрузкой связанных данных
    projects = СМР.objects.select_related('manager').prefetch_related(
        'employee_participations__employee',
        'organization_participations__organization'
    ).all()
    
    # Фильтрация по статусу
    status_filter = request.GET.get('status')
    if status_filter:
        projects = projects.filter(status=status_filter)
    
    # Поиск по названию
    search_query = request.GET.get('search')
    if search_query:
        projects = projects.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(address__icontains=search_query)
        )
    
    # Сортировка
    sort_by = request.GET.get('sort', '-start_date')
    projects = projects.order_by(sort_by)
    
    # Пагинация
    paginator = Paginator(projects, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Статистика
    total_projects = projects.count()
    active_projects = projects.filter(status='in_progress').count()
    completed_projects = projects.filter(status='completed').count()
    
    context = {
        'page_obj': page_obj,
        'total_projects': total_projects,
        'active_projects': active_projects,
        'completed_projects': completed_projects,
        'status_choices': СМР.STATUS_CHOICES,
        'current_status': status_filter,
        'search_query': search_query,
        'sort_by': sort_by,
        'title': 'Проекты СМР'
    }
    
    return render(request, 'projects/projects_list.html', context)


@login_required
def project_detail(request, project_id):
    """Детальная информация о проекте СМР"""
    project = get_object_or_404(СМР, pk=project_id)
    
    # Получаем или создаем обзор проекта
    overview, created = ProjectOverview.objects.get_or_create(smr_project=project)
    if created or request.GET.get('refresh_stats'):
        overview.update_statistics()
    
    # Получаем участников проекта
    employee_participations = overview.get_employee_participations()
    organization_participations = overview.get_organization_participations()
    
    # Получаем табели проекта
    time_sheets = TimeSheet.objects.filter(smr_project=project).order_by('-year', '-month')
    
    # Группируем сотрудников по организациям для табеля
    employees_by_org = {}
    if employee_participations and employee_participations.exists():
        for participation in employee_participations:
            # Проверяем, есть ли у сотрудника организация
            try:
                organization = participation.employee.organization
            except:
                organization = None
                
            if organization:
                if organization.id not in employees_by_org:
                    employees_by_org[organization.id] = {
                        'organization': organization,
                        'employees': []
                    }
                employees_by_org[organization.id]['employees'].append(participation.employee)
    
    # Также получаем всех сотрудников проекта для отображения в списке участников
    all_project_employees = ProjectParticipation.objects.filter(
        smr_project=project,
        is_active=True
    ).select_related('employee', 'employee__organization')
    
    context = {
        'project': project,
        'overview': overview,
        'employee_participations': employee_participations,
        'organization_participations': organization_participations,
        'time_sheets': time_sheets,
        'employees_by_org': employees_by_org,
        'all_project_employees': all_project_employees,
        'title': f'Проект: {project.name}'
    }
    
    return render(request, 'projects/project_detail.html', context)


@login_required
def project_timesheet(request, project_id, timesheet_id=None):
    """Табель учета рабочего времени для проекта"""
    project = get_object_or_404(СМР, pk=project_id)
    
    if timesheet_id:
        # Редактирование существующего табеля
        time_sheet = get_object_or_404(TimeSheet, pk=timesheet_id, smr_project=project)
    else:
        # Создание нового табеля
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        time_sheet, created = TimeSheet.objects.get_or_create(
            smr_project=project,
            month=current_month,
            year=current_year,
            defaults={'created_by': request.user}
        )
    
    # Получаем всех сотрудников, прикрепленных к проекту
    project_employees = ProjectParticipation.objects.filter(
        smr_project=project,
        is_active=True
    ).select_related('employee', 'employee__organization')
    
    # Получаем существующие записи табеля
    existing_entries = TimeSheetEntry.objects.filter(time_sheet=time_sheet).select_related(
        'employee', 'organization'
    )
    
    # Создаем записи в табеле для сотрудников, которых еще нет
    added_employees = []
    for participation in project_employees:
        employee = participation.employee
        organization = employee.organization if hasattr(employee, 'organization') and employee.organization else None
        
        if organization:
            # Проверяем, есть ли уже запись для этого сотрудника
            existing_entry = existing_entries.filter(employee=employee).first()
            
            if not existing_entry:
                # Создаем новую запись в табеле
                TimeSheetEntry.objects.create(
                    time_sheet=time_sheet,
                    employee=employee,
                    organization=organization
                )
                added_employees.append(employee.full_name)
    
    # Показываем сообщение о добавленных сотрудниках
    if added_employees:
        if len(added_employees) == 1:
            messages.info(request, f'Сотрудник {added_employees[0]} автоматически добавлен в табель')
        else:
            messages.info(request, f'В табель автоматически добавлены сотрудники: {", ".join(added_employees)}')
    
    # Теперь получаем все записи табеля (включая только что созданные)
    entries = TimeSheetEntry.objects.filter(time_sheet=time_sheet).select_related(
        'employee', 'organization'
    ).order_by('organization__name', 'employee__last_name')
    
    # Группируем записи по организациям
    entries_by_org = {}
    if entries and entries.exists():
        for entry in entries:
            if entry.organization:
                org_id = entry.organization.id
                if org_id not in entries_by_org:
                    entries_by_org[org_id] = {
                        'organization': entry.organization,
                        'entries': []
                    }
                entries_by_org[org_id]['entries'].append(entry)
    
    # Получаем количество дней в месяце
    days_in_month = time_sheet.days_in_month
    
    # Получаем названия дней недели
    weekdays = []
    for day in range(1, days_in_month + 1):
        try:
            weekday = date(time_sheet.year, time_sheet.month, day).strftime('%A')
            weekdays.append({
                'day': day,
                'weekday': weekday,
                'is_weekend': weekday in ['Saturday', 'Sunday']
            })
        except ValueError:
            continue
    
    if request.method == 'POST':
        # Обработка данных табеля
        if 'save_timesheet' in request.POST:
            # Сохранение записей табеля
            if entries and entries.exists():
                for entry in entries:
                    for day in range(1, days_in_month + 1):
                        day_str = str(day)
                        
                        # Получаем данные из формы
                        arrival_key = f'arrival_{entry.id}_{day}'
                        departure_key = f'departure_{entry.id}_{day}'
                        hours_key = f'hours_{entry.id}_{day}'
                        notes_key = f'notes_{entry.id}_{day}'
                        
                        arrival = request.POST.get(arrival_key)
                        departure = request.POST.get(departure_key)
                        hours = request.POST.get(hours_key)
                        notes = request.POST.get(notes_key)
                        
                        if arrival or departure or hours or notes:
                            entry.set_day_record(day, arrival, departure, hours, notes)
            
            messages.success(request, 'Табель успешно сохранен!')
            return redirect('projects:project_timesheet', project_id=project.id, timesheet_id=time_sheet.id)
    
    # Получаем всех сотрудников проекта для формы добавления
    all_project_employees = ProjectParticipation.objects.filter(
        smr_project=project,
        is_active=True
    ).select_related('employee', 'employee__organization')
    
    # Группируем их по организациям для формы
    employees_by_org_form = {}
    for participation in all_project_employees:
        employee = participation.employee
        organization = employee.organization if hasattr(employee, 'organization') and employee.organization else None
        
        if organization:
            if organization.id not in employees_by_org_form:
                employees_by_org_form[organization.id] = {
                    'organization': organization,
                    'employees': []
                }
            employees_by_org_form[organization.id]['employees'].append(employee)
    
    # Получаем список уже добавленных сотрудников
    added_employee_ids = [entry.employee.id for entry in entries]
    
    context = {
        'project': project,
        'time_sheet': time_sheet,
        'entries_by_org': entries_by_org,
        'days_in_month': days_in_month,
        'weekdays': weekdays,
        'employees_by_org': employees_by_org_form,  # Для формы добавления
        'added_employee_ids': added_employee_ids,  # ID уже добавленных сотрудников
        'title': f'Табель проекта: {project.name} - {time_sheet.month_name} {time_sheet.year}'
    }
    
    return render(request, 'projects/project_timesheet.html', context)


@login_required
def create_timesheet_entry(request, project_id, timesheet_id):
    """Создание записи в табеле для сотрудника"""
    if request.method == 'POST':
        employee_id = request.POST.get('employee')
        organization_id = request.POST.get('organization')
        
        if employee_id and organization_id:
            time_sheet = get_object_or_404(TimeSheet, pk=timesheet_id)
            employee = get_object_or_404(Employee, pk=employee_id)
            organization = get_object_or_404(Organization, pk=organization_id)
            
            # Проверяем, что сотрудник участвует в проекте
            participation = ProjectParticipation.objects.filter(
                employee=employee,
                smr_project=time_sheet.smr_project,
                is_active=True
            ).first()
            
            if participation:
                # Создаем запись в табеле
                entry, created = TimeSheetEntry.objects.get_or_create(
                    time_sheet=time_sheet,
                    employee=employee,
                    organization=organization
                )
                
                if created:
                    messages.success(request, f'Сотрудник {employee.full_name} добавлен в табель')
                else:
                    messages.info(request, f'Сотрудник {employee.full_name} уже есть в табеле')
            else:
                messages.error(request, f'Сотрудник {employee.full_name} не участвует в проекте')
        else:
            messages.error(request, 'Необходимо выбрать сотрудника и организацию')
    
    return redirect('projects:project_timesheet', project_id=project_id, timesheet_id=timesheet_id)


@login_required
def delete_timesheet_entry(request, project_id, timesheet_id, entry_id):
    """Удаление записи из табеля"""
    entry = get_object_or_404(TimeSheetEntry, pk=entry_id, time_sheet__smr_project_id=project_id)
    employee_name = entry.employee.full_name
    entry.delete()
    messages.success(request, f'Запись для сотрудника {employee_name} удалена из табеля')
    
    return redirect('projects:project_timesheet', project_id=project_id, timesheet_id=timesheet_id)
