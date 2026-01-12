from django.contrib import admin
from django.shortcuts import render, get_object_or_404
from django.urls import path
from django.utils.html import format_html
from django.urls import reverse
from django.http import HttpResponseRedirect
from .models import (
    Organization, Employee, OrganizationContact, OrganizationDocument, EmployeeDocument, ProjectParticipation, OrganizationProjectParticipation,
    TimeSheet, TimeSheetEntry
)


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ['organization_link', 'organization_type', 'status', 'inn', 'phone', 'created_at']
    list_filter = ['organization_type', 'status', 'created_at']
    search_fields = ['name', 'short_name', 'inn', 'phone', 'email']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    change_list_template = 'admin/participants/organization/change_list.html'
    
    def organization_link(self, obj):
        """Ссылка на карточку организации"""
        url = reverse('participants:organization_card_detail', args=[obj.pk])
        return format_html('<a href="{}">{}</a>', url, obj.name)
    organization_link.short_description = 'Название организации'
    organization_link.admin_order_field = 'name'
    
    def changelist_view(self, request, extra_context=None):
        """Перенаправление на страницу карточек организаций или показ стандартного списка"""
        if request.GET.get('standard') == '1':
            # Показываем стандартный список Django админки
            return super().changelist_view(request, extra_context)
        else:
            # Перенаправляем на страницу карточек
            return HttpResponseRedirect(reverse('participants:organization_cards'))
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'short_name', 'organization_type', 'status')
        }),
        ('Юридическая информация', {
            'fields': ('inn', 'kpp', 'ogrn', 'legal_address', 'actual_address')
        }),
        ('Контактная информация', {
            'fields': ('phone', 'email', 'website')
        }),
        ('Описание', {
            'fields': ('description', 'notes')
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<int:pk>/card/', self.admin_site.admin_view(self.organization_card), name='participants_organization_card'),
        ]
        return custom_urls + urls
    
    def organization_card(self, request, pk):
        """Кастомная карточка организации"""
        organization = get_object_or_404(Organization, pk=pk)
        contacts = organization.contacts.all().select_related('employee')
        documents = organization.documents.all()
        employees = organization.employee_set.all()
        
        context = {
            'organization': organization,
            'contacts': contacts,
            'documents': documents,
            'employees': employees,
            'title': f'Карточка организации: {organization.name}',
            'opts': self.model._meta,
            'has_change_permission': self.has_change_permission(request, organization),
            'has_delete_permission': self.has_delete_permission(request, organization),
        }
        return render(request, 'admin/participants/organization/card.html', context)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['employee_link', 'employee_type', 'organization', 'position', 'status', 'phone']
    list_filter = ['employee_type', 'status', 'organization', 'created_at']
    search_fields = ['last_name', 'first_name', 'middle_name', 'position', 'phone', 'email']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    change_list_template = 'admin/participants/employee/change_list.html'
    
    def employee_link(self, obj):
        """Ссылка на карточку сотрудника"""
        url = reverse('participants:employee_detail', args=[obj.pk])
        return format_html('<a href="{}">{}</a>', url, obj.full_name)
    employee_link.short_description = 'ФИО сотрудника'
    employee_link.admin_order_field = 'last_name'
    
    def changelist_view(self, request, extra_context=None):
        """Перенаправление на страницу списка сотрудников или показ стандартного списка"""
        if request.GET.get('standard') == '1':
            # Показываем стандартный список Django админки
            return super().changelist_view(request, extra_context)
        else:
            # Перенаправляем на страницу списка сотрудников
            return HttpResponseRedirect(reverse('participants:employee_list'))
    
    def change_view(self, request, object_id, form_url='', extra_context=None):
        """Перенаправление на карточку сотрудника при просмотре/редактировании"""
        if not request.GET.get('admin') == '1':
            # Перенаправляем на карточку сотрудника
            return HttpResponseRedirect(reverse('participants:employee_detail', args=[object_id]))
        return super().change_view(request, object_id, form_url, extra_context)
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('first_name', 'last_name', 'middle_name', 'employee_type', 'status')
        }),
        ('Организация и должность', {
            'fields': ('organization', 'position', 'department')
        }),
        ('Контактная информация', {
            'fields': ('phone', 'email', 'work_phone', 'work_email')
        }),
        ('Личная информация', {
            'fields': ('birth_date', 'photo')
        }),
        ('Паспортные данные', {
            'fields': ('passport_series', 'passport_number', 'passport_issued_by', 'passport_issue_date'),
            'classes': ('collapse',)
        }),
        ('Дополнительная информация', {
            'fields': ('skills', 'experience_years', 'education', 'notes')
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<int:pk>/card/', self.admin_site.admin_view(self.employee_card), name='participants_employee_card'),
        ]
        return custom_urls + urls
    
    def employee_card(self, request, pk):
        """Кастомная карточка сотрудника"""
        employee = get_object_or_404(Employee, pk=pk)
        
        context = {
            'employee': employee,
            'title': f'Карточка сотрудника: {employee.full_name}',
            'opts': self.model._meta,
            'has_change_permission': self.has_change_permission(request, employee),
            'has_delete_permission': self.has_delete_permission(request, employee),
        }
        return render(request, 'admin/participants/employee/card.html', context)


@admin.register(OrganizationContact)
class OrganizationContactAdmin(admin.ModelAdmin):
    list_display = ['organization', 'employee', 'is_primary', 'position']
    list_filter = ['is_primary', 'organization']
    search_fields = ['organization__name', 'employee__last_name', 'employee__first_name']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('organization', 'employee', 'is_primary')
        }),
        ('Дополнительно', {
            'fields': ('position', 'notes')
        }),
    )


@admin.register(OrganizationDocument)
class OrganizationDocumentAdmin(admin.ModelAdmin):
    list_display = ['organization', 'document_type', 'title', 'number', 'issue_date', 'expiry_date', 'is_expired']
    list_filter = ['document_type', 'issue_date', 'expiry_date', 'created_at']
    search_fields = ['organization__name', 'title', 'number']
    readonly_fields = ['created_at', 'is_expired']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('organization', 'document_type', 'title', 'number')
        }),
        ('Даты', {
            'fields': ('issue_date', 'expiry_date')
        }),
        ('Файл', {
            'fields': ('file',)
        }),
        ('Дополнительно', {
            'fields': ('notes',)
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(EmployeeDocument)
class EmployeeDocumentAdmin(admin.ModelAdmin):
    list_display = ['employee', 'document_type', 'title', 'number', 'issue_date', 'expiry_date', 'is_expired']
    list_filter = ['document_type', 'issue_date', 'expiry_date', 'created_at']
    search_fields = ['employee__last_name', 'employee__first_name', 'title', 'number']
    readonly_fields = ['created_at', 'is_expired']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('employee', 'document_type', 'title', 'number')
        }),
        ('Даты', {
            'fields': ('issue_date', 'expiry_date')
        }),
        ('Файл', {
            'fields': ('file',)
        }),
        ('Дополнительно', {
            'fields': ('notes',)
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ProjectParticipation)
class ProjectParticipationAdmin(admin.ModelAdmin):
    list_display = ['employee', 'smr_project', 'role', 'start_date', 'end_date', 'is_active', 'duration_days']
    list_filter = ['role', 'is_active', 'start_date', 'end_date', 'smr_project__status']
    search_fields = ['employee__last_name', 'employee__first_name', 'smr_project__name']
    readonly_fields = ['created_at', 'updated_at', 'duration_days']
    date_hierarchy = 'start_date'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('employee', 'smr_project', 'role')
        }),
        ('Период участия', {
            'fields': ('start_date', 'end_date', 'is_active')
        }),
        ('Дополнительно', {
            'fields': ('notes',)
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at', 'duration_days'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('employee', 'smr_project')


@admin.register(OrganizationProjectParticipation)
class OrganizationProjectParticipationAdmin(admin.ModelAdmin):
    list_display = ['organization', 'smr_project', 'role', 'contract_number', 'contract_amount', 'start_date', 'end_date', 'is_active']
    list_filter = ['role', 'is_active', 'start_date', 'end_date', 'smr_project__status']
    search_fields = ['organization__name', 'smr_project__name', 'contract_number']
    readonly_fields = ['created_at', 'updated_at', 'duration_days']
    date_hierarchy = 'start_date'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('organization', 'smr_project', 'role')
        }),
        ('Договор', {
            'fields': ('contract_number', 'contract_date', 'contract_amount')
        }),
        ('Период работ', {
            'fields': ('start_date', 'end_date', 'is_active')
        }),
        ('Дополнительно', {
            'fields': ('notes',)
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at', 'duration_days'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('organization', 'smr_project')


@admin.register(TimeSheet)
class TimeSheetAdmin(admin.ModelAdmin):
    list_display = ['smr_project', 'month', 'year', 'is_closed', 'created_by', 'created_at']
    list_filter = ['is_closed', 'month', 'year', 'smr_project__status']
    search_fields = ['smr_project__name', 'notes']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('smr_project', 'month', 'year', 'is_closed')
        }),
        ('Дополнительно', {
            'fields': ('notes',)
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('smr_project', 'created_by')


@admin.register(TimeSheetEntry)
class TimeSheetEntryAdmin(admin.ModelAdmin):
    list_display = ['time_sheet', 'employee', 'organization', 'total_hours', 'total_days', 'updated_at']
    list_filter = ['time_sheet__is_closed', 'organization', 'time_sheet__month', 'time_sheet__year']
    search_fields = ['employee__last_name', 'employee__first_name', 'organization__name', 'time_sheet__smr_project__name']
    readonly_fields = ['created_at', 'updated_at', 'total_hours', 'total_days']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('time_sheet', 'employee', 'organization')
        }),
        ('Данные по дням', {
            'fields': ('daily_records',),
            'description': 'Записи по дням месяца в формате JSON'
        }),
        ('Итоги', {
            'fields': ('total_hours', 'total_days'),
            'classes': ('collapse',)
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('time_sheet__smr_project', 'employee', 'organization')
