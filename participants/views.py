from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.http import JsonResponse
from django.db import IntegrityError
from .models import Organization, Employee, OrganizationContact, OrganizationDocument, EmployeeDocument, ProjectParticipation, OrganizationProjectParticipation
from .forms import OrganizationForm, EmployeeForm, OrganizationDocumentForm, OrganizationContactForm, EmployeeDocumentForm, ProjectParticipationForm, OrganizationProjectParticipationForm


@login_required
def organization_list(request):
    """Список организаций"""
    organizations = Organization.objects.all().order_by('name')
    context = {
        'organizations': organizations,
        'title': 'Организации'
    }
    return render(request, 'participants/organization_cards.html', context)


@login_required
def organization_detail(request, pk):
    """Детальная информация об организации"""
    organization = get_object_or_404(Organization, pk=pk)
    employees = organization.employee_set.all()
    context = {
        'organization': organization,
        'employees': employees,
        'title': f'Организация: {organization.name}'
    }
    return render(request, 'participants/organization_detail.html', context)


@login_required
def employee_list(request):
    """Список сотрудников"""
    employees = Employee.objects.all().order_by('last_name', 'first_name')
    context = {
        'employees': employees,
        'title': 'Сотрудники'
    }
    return render(request, 'participants/employee_list.html', context)


@login_required
def employee_detail(request, pk):
    """Детальная информация о сотруднике"""
    employee = get_object_or_404(Employee, pk=pk)
    documents = employee.documents.all()
    context = {
        'employee': employee,
        'documents': documents,
        'title': f'Сотрудник: {employee.full_name}'
    }
    return render(request, 'participants/employee_detail.html', context)


@login_required
def participants_dashboard(request):
    """Дашборд участников"""
    # Статистика организаций
    total_organizations = Organization.objects.count()
    active_organizations = Organization.objects.filter(status='active').count()
    contractors = Organization.objects.filter(organization_type='contractor').count()
    suppliers = Organization.objects.filter(organization_type='supplier').count()
    
    # Статистика сотрудников
    total_employees = Employee.objects.count()
    active_employees = Employee.objects.filter(status='active').count()
    internal_employees = Employee.objects.filter(employee_type='internal').count()
    contractor_employees = Employee.objects.filter(employee_type='contractor').count()
    
    # Последние записи
    recent_organizations = Organization.objects.order_by('-created_at')[:5]
    recent_employees = Employee.objects.order_by('-created_at')[:5]
    
    context = {
        'total_organizations': total_organizations,
        'active_organizations': active_organizations,
        'contractors': contractors,
        'suppliers': suppliers,
        'total_employees': total_employees,
        'active_employees': active_employees,
        'internal_employees': internal_employees,
        'contractor_employees': contractor_employees,
        'recent_organizations': recent_organizations,
        'recent_employees': recent_employees,
        'title': 'Участники'
    }
    return render(request, 'participants/dashboard.html', context)


@login_required
def organization_cards(request):
    """Страница с карточками всех организаций"""
    organizations = Organization.objects.all().order_by('name')
    context = {
        'organizations': organizations,
        'title': 'Карточки организаций'
    }
    return render(request, 'participants/organization_cards.html', context)


@login_required
def organization_card_detail(request, pk):
    """Детальная карточка организации в дашборде"""
    organization = get_object_or_404(Organization, pk=pk)
    contacts = organization.contacts.all().select_related('employee')
    documents = organization.documents.all()
    employees = organization.employee_set.all()
    
    context = {
        'organization': organization,
        'contacts': contacts,
        'documents': documents,
        'employees': employees,
        'title': f'Карточка организации: {organization.name}'
    }
    return render(request, 'participants/organization_card_detail.html', context)


# Формы для организаций
@login_required
def organization_create(request):
    """Создание новой организации"""
    if request.method == 'POST':
        form = OrganizationForm(request.POST)
        if form.is_valid():
            organization = form.save(commit=False)
            organization.created_by = request.user
            organization.save()
            messages.success(request, f'Организация "{organization.name}" успешно создана!')
            return redirect('participants:organization_card_detail', pk=organization.pk)
    else:
        form = OrganizationForm()
    
    context = {
        'form': form,
        'title': 'Создание организации',
        'action': 'create'
    }
    return render(request, 'participants/organization_form.html', context)


@login_required
def organization_edit(request, pk):
    """Редактирование организации"""
    organization = get_object_or_404(Organization, pk=pk)
    
    if request.method == 'POST':
        form = OrganizationForm(request.POST, instance=organization)
        if form.is_valid():
            organization = form.save()
            messages.success(request, f'Организация "{organization.name}" успешно обновлена!')
            return redirect('participants:organization_card_detail', pk=organization.pk)
    else:
        form = OrganizationForm(instance=organization)
    
    context = {
        'form': form,
        'organization': organization,
        'title': f'Редактирование организации: {organization.name}',
        'action': 'edit'
    }
    return render(request, 'participants/organization_form.html', context)


@login_required
def organization_delete(request, pk):
    """Удаление организации"""
    organization = get_object_or_404(Organization, pk=pk)
    
    if request.method == 'POST':
        organization_name = organization.name
        organization.delete()
        messages.success(request, f'Организация "{organization_name}" успешно удалена!')
        return redirect('participants:organization_cards')
    
    context = {
        'organization': organization,
        'title': f'Удаление организации: {organization.name}'
    }
    return render(request, 'participants/organization_confirm_delete.html', context)


# Управление сотрудниками организации
@login_required
def organization_employees(request, org_pk):
    """Список сотрудников организации"""
    organization = get_object_or_404(Organization, pk=org_pk)
    employees = organization.employee_set.all().order_by('last_name', 'first_name')
    
    # Статистика сотрудников
    total_employees = employees.count()
    active_employees = employees.filter(status='active').count()
    internal_employees = employees.filter(employee_type='internal').count()
    contractor_employees = employees.filter(employee_type='contractor').count()
    
    context = {
        'organization': organization,
        'employees': employees,
        'total_employees': total_employees,
        'active_employees': active_employees,
        'internal_employees': internal_employees,
        'contractor_employees': contractor_employees,
        'title': f'Сотрудники организации: {organization.name}'
    }
    return render(request, 'participants/organization_employees.html', context)


@login_required
def organization_employee_create(request, org_pk):
    """Создание сотрудника для организации"""
    organization = get_object_or_404(Organization, pk=org_pk)
    
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES)
        if form.is_valid():
            employee = form.save(commit=False)
            employee.organization = organization
            employee.created_by = request.user
            employee.save()
            messages.success(request, f'Сотрудник "{employee.full_name}" успешно добавлен в организацию!')
            return redirect('participants:organization_employees', org_pk=organization.pk)
    else:
        form = EmployeeForm(initial={'organization': organization})
    
    context = {
        'form': form,
        'organization': organization,
        'title': f'Добавление сотрудника в организацию: {organization.name}',
        'action': 'create'
    }
    return render(request, 'participants/organization_employee_form.html', context)


@login_required
def organization_employee_edit(request, org_pk, pk):
    """Редактирование сотрудника организации"""
    organization = get_object_or_404(Organization, pk=org_pk)
    employee = get_object_or_404(Employee, pk=pk, organization=organization)
    
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES, instance=employee)
        if form.is_valid():
            employee = form.save()
            messages.success(request, f'Сотрудник "{employee.full_name}" успешно обновлен!')
            return redirect('participants:organization_employees', org_pk=organization.pk)
    else:
        form = EmployeeForm(instance=employee)
    
    context = {
        'form': form,
        'employee': employee,
        'organization': organization,
        'title': f'Редактирование сотрудника: {employee.full_name}',
        'action': 'edit'
    }
    return render(request, 'participants/organization_employee_form.html', context)


@login_required
def organization_employee_delete(request, org_pk, pk):
    """Удаление сотрудника организации"""
    organization = get_object_or_404(Organization, pk=org_pk)
    employee = get_object_or_404(Employee, pk=pk, organization=organization)
    
    if request.method == 'POST':
        employee_name = employee.full_name
        employee.delete()
        messages.success(request, f'Сотрудник "{employee_name}" успешно удален из организации!')
        return redirect('participants:organization_employees', org_pk=organization.pk)
    
    context = {
        'employee': employee,
        'organization': organization,
        'title': f'Удаление сотрудника: {employee.full_name}'
    }
    return render(request, 'participants/organization_employee_confirm_delete.html', context)


# Формы для сотрудников
@login_required
def employee_create(request):
    """Создание нового сотрудника"""
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES)
        if form.is_valid():
            employee = form.save(commit=False)
            employee.created_by = request.user
            employee.save()
            messages.success(request, f'Сотрудник "{employee.full_name}" успешно создан!')
            return redirect('participants:employee_detail', pk=employee.pk)
    else:
        form = EmployeeForm()
    
    context = {
        'form': form,
        'title': 'Создание сотрудника',
        'action': 'create'
    }
    return render(request, 'participants/employee_form.html', context)


@login_required
def employee_edit(request, pk):
    """Редактирование сотрудника"""
    employee = get_object_or_404(Employee, pk=pk)
    
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES, instance=employee)
        if form.is_valid():
            employee = form.save()
            messages.success(request, f'Сотрудник "{employee.full_name}" успешно обновлен!')
            return redirect('participants:employee_detail', pk=employee.pk)
    else:
        form = EmployeeForm(instance=employee)
    
    context = {
        'form': form,
        'employee': employee,
        'title': f'Редактирование сотрудника: {employee.full_name}',
        'action': 'edit'
    }
    return render(request, 'participants/employee_form.html', context)


@login_required
def employee_delete(request, pk):
    """Удаление сотрудника"""
    employee = get_object_or_404(Employee, pk=pk)
    
    if request.method == 'POST':
        employee_name = employee.full_name
        employee.delete()
        messages.success(request, f'Сотрудник "{employee_name}" успешно удален!')
        return redirect('participants:employee_list')
    
    context = {
        'employee': employee,
        'title': f'Удаление сотрудника: {employee.full_name}'
    }
    return render(request, 'participants/employee_confirm_delete.html', context)


# Формы для документов организаций
@login_required
def organization_document_create(request, org_pk):
    """Создание документа организации"""
    organization = get_object_or_404(Organization, pk=org_pk)
    
    if request.method == 'POST':
        form = OrganizationDocumentForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save(commit=False)
            document.organization = organization
            document.created_by = request.user
            document.save()
            messages.success(request, f'Документ "{document.title}" успешно создан!')
            return redirect('participants:organization_card_detail', pk=organization.pk)
    else:
        form = OrganizationDocumentForm()
    
    context = {
        'form': form,
        'organization': organization,
        'title': f'Создание документа для организации: {organization.name}',
        'action': 'create'
    }
    return render(request, 'participants/organization_document_form.html', context)


@login_required
def organization_document_edit(request, pk):
    """Редактирование документа организации"""
    document = get_object_or_404(OrganizationDocument, pk=pk)
    
    if request.method == 'POST':
        form = OrganizationDocumentForm(request.POST, request.FILES, instance=document)
        if form.is_valid():
            document = form.save()
            messages.success(request, f'Документ "{document.title}" успешно обновлен!')
            return redirect('participants:organization_card_detail', pk=document.organization.pk)
    else:
        form = OrganizationDocumentForm(instance=document)
    
    context = {
        'form': form,
        'document': document,
        'organization': document.organization,
        'title': f'Редактирование документа: {document.title}',
        'action': 'edit'
    }
    return render(request, 'participants/organization_document_form.html', context)


@login_required
def organization_document_delete(request, pk):
    """Удаление документа организации"""
    document = get_object_or_404(OrganizationDocument, pk=pk)
    
    if request.method == 'POST':
        document_title = document.title
        organization_pk = document.organization.pk
        document.delete()
        messages.success(request, f'Документ "{document_title}" успешно удален!')
        return redirect('participants:organization_card_detail', pk=organization_pk)
    
    context = {
        'document': document,
        'organization': document.organization,
        'title': f'Удаление документа: {document.title}'
    }
    return render(request, 'participants/organization_document_confirm_delete.html', context)


# Формы для контактов организаций
@login_required
def organization_contact_create(request, org_pk):
    """Создание контакта организации"""
    organization = get_object_or_404(Organization, pk=org_pk)
    
    if request.method == 'POST':
        form = OrganizationContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.organization = organization
            contact.save()
            messages.success(request, f'Контакт "{contact.employee.full_name}" успешно добавлен!')
            return redirect('participants:organization_card_detail', pk=organization.pk)
    else:
        form = OrganizationContactForm()
    
    context = {
        'form': form,
        'organization': organization,
        'title': f'Добавление контакта для организации: {organization.name}',
        'action': 'create'
    }
    return render(request, 'participants/organization_contact_form.html', context)


@login_required
def organization_contact_edit(request, pk):
    """Редактирование контакта организации"""
    contact = get_object_or_404(OrganizationContact, pk=pk)
    
    if request.method == 'POST':
        form = OrganizationContactForm(request.POST, instance=contact)
        if form.is_valid():
            contact = form.save()
            messages.success(request, f'Контакт "{contact.employee.full_name}" успешно обновлен!')
            return redirect('participants:organization_card_detail', pk=contact.organization.pk)
    else:
        form = OrganizationContactForm(instance=contact)
    
    context = {
        'form': form,
        'contact': contact,
        'organization': contact.organization,
        'title': f'Редактирование контакта: {contact.employee.full_name}',
        'action': 'edit'
    }
    return render(request, 'participants/organization_contact_form.html', context)


@login_required
def organization_contact_delete(request, pk):
    """Удаление контакта организации"""
    contact = get_object_or_404(OrganizationContact, pk=pk)
    
    if request.method == 'POST':
        contact_name = contact.employee.full_name
        organization_pk = contact.organization.pk
        contact.delete()
        messages.success(request, f'Контакт "{contact_name}" успешно удален!')
        return redirect('participants:organization_card_detail', pk=organization_pk)
    
    context = {
        'contact': contact,
        'organization': contact.organization,
        'title': f'Удаление контакта: {contact.employee.full_name}'
    }
    return render(request, 'participants/organization_contact_confirm_delete.html', context)


# Формы для документов сотрудников
@login_required
def employee_document_create(request, emp_pk):
    """Создание документа сотрудника"""
    employee = get_object_or_404(Employee, pk=emp_pk)
    
    if request.method == 'POST':
        form = EmployeeDocumentForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save(commit=False)
            document.employee = employee
            document.created_by = request.user
            document.save()
            messages.success(request, f'Документ "{document.title}" успешно создан!')
            return redirect('participants:employee_detail', pk=employee.pk)
    else:
        form = EmployeeDocumentForm()
    
    context = {
        'form': form,
        'employee': employee,
        'title': f'Создание документа для сотрудника: {employee.full_name}',
        'action': 'create'
    }
    return render(request, 'participants/employee_document_form.html', context)


@login_required
def employee_document_edit(request, pk):
    """Редактирование документа сотрудника"""
    document = get_object_or_404(EmployeeDocument, pk=pk)
    
    if request.method == 'POST':
        form = EmployeeDocumentForm(request.POST, request.FILES, instance=document)
        if form.is_valid():
            document = form.save()
            messages.success(request, f'Документ "{document.title}" успешно обновлен!')
            return redirect('participants:employee_detail', pk=document.employee.pk)
    else:
        form = EmployeeDocumentForm(instance=document)
    
    context = {
        'form': form,
        'document': document,
        'employee': document.employee,
        'title': f'Редактирование документа: {document.title}',
        'action': 'edit'
    }
    return render(request, 'participants/employee_document_form.html', context)


@login_required
def employee_document_delete(request, pk):
    """Удаление документа сотрудника"""
    document = get_object_or_404(EmployeeDocument, pk=pk)
    
    if request.method == 'POST':
        document_title = document.title
        employee_pk = document.employee.pk
        document.delete()
        messages.success(request, f'Документ "{document_title}" успешно удален!')
        return redirect('participants:employee_detail', pk=employee_pk)
    
    context = {
        'document': document,
        'employee': document.employee,
        'title': f'Удаление документа: {document.title}'
    }
    return render(request, 'participants/employee_document_confirm_delete.html', context)


@login_required
def employee_project_participation_list(request, employee_id):
    """Список участий сотрудника в проектах"""
    employee = get_object_or_404(Employee, pk=employee_id)
    participations = ProjectParticipation.objects.filter(employee=employee).select_related('smr_project')
    
    context = {
        'employee': employee,
        'participations': participations,
        'title': f'Участие в проектах: {employee.full_name}'
    }
    return render(request, 'participants/employee_project_participation_list.html', context)


@login_required
def employee_project_participation_create(request, employee_id):
    """Создание участия сотрудника в проекте"""
    employee = get_object_or_404(Employee, pk=employee_id)
    
    if request.method == 'POST':
        form = ProjectParticipationForm(request.POST)
        if form.is_valid():
            participation = form.save(commit=False)
            participation.employee = employee
            participation.created_by = request.user
            participation.save()
            messages.success(request, f'Сотрудник {employee.full_name} успешно добавлен к проекту {participation.smr_project.name}')
            return redirect('participants:employee_project_participation_list', employee_id=employee_id)
    else:
        form = ProjectParticipationForm()
    
    context = {
        'form': form,
        'employee': employee,
        'title': f'Добавить к проекту: {employee.full_name}'
    }
    return render(request, 'participants/employee_project_participation_form.html', context)


@login_required
def employee_project_participation_edit(request, participation_id):
    """Редактирование участия сотрудника в проекте"""
    participation = get_object_or_404(ProjectParticipation, pk=participation_id)
    
    if request.method == 'POST':
        form = ProjectParticipationForm(request.POST, instance=participation)
        if form.is_valid():
            form.save()
            messages.success(request, 'Участие в проекте успешно обновлено')
            return redirect('participants:employee_project_participation_list', employee_id=participation.employee.id)
    else:
        form = ProjectParticipationForm(instance=participation)
    
    context = {
        'form': form,
        'participation': participation,
        'employee': participation.employee,
        'title': f'Редактировать участие: {participation.employee.full_name}'
    }
    return render(request, 'participants/employee_project_participation_form.html', context)


@login_required
def employee_project_participation_delete(request, participation_id):
    """Удаление участия сотрудника в проекте"""
    participation = get_object_or_404(ProjectParticipation, pk=participation_id)
    employee_id = participation.employee.id
    
    if request.method == 'POST':
        participation.delete()
        messages.success(request, 'Участие в проекте успешно удалено')
        return redirect('participants:employee_project_participation_list', employee_id=employee_id)
    
    context = {
        'participation': participation,
        'employee': participation.employee,
        'title': f'Удалить участие: {participation.employee.full_name}'
    }
    return render(request, 'participants/employee_project_participation_confirm_delete.html', context)


@login_required
def organization_project_participation_list(request, organization_id):
    """Список участий организации в проектах"""
    organization = get_object_or_404(Organization, pk=organization_id)
    participations = OrganizationProjectParticipation.objects.filter(organization=organization).select_related('smr_project')
    
    context = {
        'organization': organization,
        'participations': participations,
        'title': f'Участие в проектах: {organization.name}'
    }
    return render(request, 'participants/organization_project_participation_list.html', context)


@login_required
def organization_project_participation_create(request, organization_id):
    """Создание участия организации в проекте"""
    organization = get_object_or_404(Organization, pk=organization_id)
    
    if request.method == 'POST':
        form = OrganizationProjectParticipationForm(request.POST, organization=organization)
        if form.is_valid():
            try:
                participation = form.save(commit=False)
                participation.organization = organization
                participation.created_by = request.user
                participation.save()
                messages.success(request, f'Организация {organization.name} успешно добавлена к проекту {participation.smr_project.name}')
                return redirect('participants:organization_project_participation_list', organization_id=organization_id)
            except IntegrityError:
                messages.error(request, f'Организация {organization.name} уже участвует в выбранном проекте')
    else:
        form = OrganizationProjectParticipationForm(organization=organization)
        
        # Проверяем, есть ли доступные проекты
        available_projects = form.fields['smr_project'].queryset
        if not available_projects.exists():
            messages.warning(request, f'Организация {organization.name} уже участвует во всех доступных проектах')
    
    context = {
        'form': form,
        'organization': organization,
        'title': f'Добавить к проекту: {organization.name}'
    }
    return render(request, 'participants/organization_project_participation_form.html', context)


@login_required
def organization_project_participation_edit(request, participation_id):
    """Редактирование участия организации в проекте"""
    participation = get_object_or_404(OrganizationProjectParticipation, pk=participation_id)
    
    if request.method == 'POST':
        form = OrganizationProjectParticipationForm(request.POST, instance=participation)
        if form.is_valid():
            form.save()
            messages.success(request, 'Участие организации в проекте успешно обновлено')
            return redirect('participants:organization_project_participation_list', organization_id=participation.organization.id)
    else:
        form = OrganizationProjectParticipationForm(instance=participation)
    
    context = {
        'form': form,
        'participation': participation,
        'organization': participation.organization,
        'title': f'Редактировать участие: {participation.organization.name}'
    }
    return render(request, 'participants/organization_project_participation_form.html', context)


@login_required
def organization_project_participation_delete(request, participation_id):
    """Удаление участия организации в проекте"""
    participation = get_object_or_404(OrganizationProjectParticipation, pk=participation_id)
    organization_id = participation.organization.id
    
    if request.method == 'POST':
        participation.delete()
        messages.success(request, 'Участие организации в проекте успешно удалено')
        return redirect('participants:organization_project_participation_list', organization_id=organization_id)
    
    context = {
        'participation': participation,
        'organization': participation.organization,
        'title': f'Удалить участие: {participation.organization.name}'
    }
    return render(request, 'participants/organization_project_participation_confirm_delete.html', context)
