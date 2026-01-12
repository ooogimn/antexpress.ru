from django.contrib import admin
from django.db import models
from django.utils.html import format_html

# Core models
from .core.models import (
    TMCCategory, TMCSubcategory, TMC, TMCRecipe, Warehouse, WarehouseTMC
)

# Document models
from .documents.models import (
    DocumentType, Document, DocumentItem, ContractorTMC
)

# Request models
from .requests.models import (
    SupplyRequest, SupplyRequestItem, RequestApproval, RequestItemDocument
)

# Invoice models
from .invoices.models import (
    Invoice, InvoiceItem, Payment, PaymentSchedule
)

# Delivery models
from .deliveries.models import (
    Delivery, DeliveryItem, UPD, UPDItem
)

# Reporting models
from .reporting.models import (
    Report, Dashboard, DashboardWidget, ReportSchedule, ReportExecution
)

# Notification models
from .notifications.models import (
    Notification, NotificationTemplate, NotificationRule, 
    NotificationLog, UserNotificationSettings, ActivityLog
)


# Core Admin
@admin.register(TMCCategory)
class TMCCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'code']
    ordering = ['name']
    readonly_fields = ['code', 'created_at']
    
    def save_model(self, request, obj, form, change):
        if not change:
            last = TMCCategory.objects.order_by('-code').first()
            if last and last.code.startswith('CAT'):
                try:
                    num = int(last.code.replace('CAT', '')) + 1
                except Exception:
                    num = 1
            else:
                num = 1
            obj.code = f'CAT{num:03d}'
        super().save_model(request, obj, form, change)


@admin.register(TMCSubcategory)
class TMCSubcategoryAdmin(admin.ModelAdmin):
    list_display = ['category', 'name', 'code', 'is_active', 'created_at']
    list_filter = ['category', 'is_active', 'created_at']
    search_fields = ['name', 'code', 'category__name']
    ordering = ['category', 'name']
    readonly_fields = ['code', 'created_at']
    
    def save_model(self, request, obj, form, change):
        if not change:
            prefix = obj.category.code
            last = TMCSubcategory.objects.filter(category=obj.category).order_by('-code').first()
            if last and last.code.startswith(prefix):
                try:
                    num = int(last.code.replace(f'{prefix}_', '')) + 1
                except Exception:
                    num = 1
            else:
                num = 1
            obj.code = f'{prefix}_{num:02d}'
        super().save_model(request, obj, form, change)


@admin.register(TMC)
class TMCAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'subcategory', 'unit', 'purchase_price', 'sale_price', 'own_price', 'is_multi_component', 'is_active']
    list_filter = ['subcategory', 'is_multi_component', 'is_active', 'created_at']
    search_fields = ['code', 'name', 'description', 'subcategory__name']
    ordering = ['code']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('code', 'name', 'subcategory', 'unit', 'is_multi_component', 'is_active')
        }),
        ('Цены', {
            'fields': ('purchase_price', 'sale_price', 'own_price')
        }),
        ('Описание', {
            'fields': ('description', 'specifications')
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(TMCRecipe)
class TMCRecipeAdmin(admin.ModelAdmin):
    list_display = ['tmc', 'component', 'quantity', 'created_at']
    list_filter = ['tmc', 'component', 'created_at']
    search_fields = ['tmc__name', 'component__name']
    ordering = ['tmc', 'component']


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'address', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['code', 'name', 'address']
    ordering = ['name']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('code', 'name', 'is_active')
        }),
        ('Адрес', {
            'fields': ('address',)
        }),
        ('Описание', {
            'fields': ('description',)
        }),
        ('Системная информация', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(WarehouseTMC)
class WarehouseTMCAdmin(admin.ModelAdmin):
    list_display = ['warehouse', 'tmc', 'quantity', 'min_quantity', 'max_quantity', 'average_price', 'last_updated']
    list_filter = ['warehouse', 'tmc', 'last_updated']
    search_fields = ['warehouse__name', 'tmc__name', 'tmc__code']
    ordering = ['warehouse', 'tmc']


# Documents Admin
@admin.register(DocumentType)
class DocumentTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'code']
    ordering = ['name']


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['number', 'document_type', 'date', 'smr', 'warehouse_from', 'warehouse_to', 'contractor', 'employee', 'status', 'created_by']
    list_filter = ['document_type', 'status', 'date', 'smr', 'created_at']
    search_fields = ['number', 'contractor__name', 'employee__last_name', 'employee__first_name', 'smr__name']
    ordering = ['-date', '-created_at']
    readonly_fields = ['created_at', 'approved_at']
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('document_type', 'number', 'date', 'status', 'smr')
        }),
        ('Участники', {
            'fields': ('warehouse_from', 'warehouse_to', 'contractor', 'employee')
        }),
        ('Согласование', {
            'fields': ('approved_by', 'approved_at')
        }),
        ('Дополнительно', {
            'fields': ('notes', 'file')
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(DocumentItem)
class DocumentItemAdmin(admin.ModelAdmin):
    list_display = ['document', 'tmc', 'quantity', 'price', 'total_amount']
    list_filter = ['document__document_type', 'document__date']
    search_fields = ['document__number', 'tmc__name', 'tmc__code']
    ordering = ['document', 'tmc']


@admin.register(ContractorTMC)
class ContractorTMCAdmin(admin.ModelAdmin):
    list_display = ['contractor', 'tmc', 'price', 'availability', 'delivery_time', 'created_at']
    list_filter = ['availability', 'delivery_time', 'created_at']
    search_fields = ['contractor__name', 'tmc__name', 'tmc__code']
    ordering = ['-created_at']


# Requests Admin
@admin.register(SupplyRequest)
class SupplyRequestAdmin(admin.ModelAdmin):
    list_display = ['number', 'title', 'requester', 'smr', 'work_order', 'priority', 'status', 'requested_date', 'required_date', 'total_amount', 'started_by']
    list_filter = ['priority', 'status', 'requested_date', 'smr', 'created_at', 'started_by']
    search_fields = ['number', 'title', 'requester__last_name', 'requester__first_name', 'smr__name', 'work_order__title']
    ordering = ['-requested_date', '-created_at']
    readonly_fields = ['created_at', 'updated_at', 'approved_at', 'started_at', 'material_requests_link']
    date_hierarchy = 'requested_date'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('number', 'title', 'description', 'smr', 'work_order')
        }),
        ('Статус и приоритет', {
            'fields': ('priority', 'status')
        }),
        ('Сроки', {
            'fields': ('requested_date', 'required_date')
        }),
        ('Участники', {
            'fields': ('requester', 'contractor')
        }),
        ('Утверждение', {
            'fields': ('approved_by', 'approved_at')
        }),
        ('Взятие в работу', {
            'fields': ('started_by', 'started_at')
        }),
        ('Связи', {
            'fields': ('material_requests_link',),
            'classes': ('collapse',)
        }),
        ('Дополнительно', {
            'fields': ('notes', 'total_amount')
        }),
        ('Системные поля', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('smr', 'work_order', 'requester', 'started_by')
    
    def material_requests_link(self, obj):
        """Ссылки на связанные заявки на материалы"""
        material_requests = obj.material_requests.all()
        if material_requests:
            links = []
            for mr in material_requests:
                links.append(
                    f'<a href="/admin/production/materialrequest/{mr.id}/change/" target="_blank">'
                    f'{mr.material.name} - {mr.quantity} {mr.material.unit}</a>'
                )
            return format_html('<br>'.join(links))
        return "Нет связанных заявок на материалы"
    material_requests_link.short_description = 'Заявки на материалы'


@admin.register(SupplyRequestItem)
class SupplyRequestItemAdmin(admin.ModelAdmin):
    list_display = ['request', 'tmc', 'quantity', 'estimated_price', 'total_amount']
    list_filter = ['request__priority', 'request__status']
    search_fields = ['request__number', 'tmc__name', 'tmc__code']
    ordering = ['request', 'tmc']


@admin.register(RequestApproval)
class RequestApprovalAdmin(admin.ModelAdmin):
    list_display = ['request', 'approver', 'approved', 'approved_at']
    list_filter = ['approved', 'approved_at']
    search_fields = ['request__number', 'approver__username']
    ordering = ['-approved_at']


# Invoices Admin
@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['number', 'contractor', 'smr', 'invoice_date', 'due_date', 'status', 'total_amount']
    list_filter = ['status', 'invoice_date', 'due_date', 'smr', 'created_at']
    search_fields = ['number', 'contractor__name', 'smr__name']
    ordering = ['-invoice_date', '-created_at']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'invoice_date'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('number', 'contractor', 'smr')
        }),
        ('Даты', {
            'fields': ('invoice_date', 'due_date')
        }),
        ('Статус', {
            'fields': ('status',)
        }),
        ('Суммы', {
            'fields': ('subtotal', 'vat_amount', 'total_amount')
        }),
        ('Дополнительно', {
            'fields': ('notes', 'file')
        }),
        ('Системные поля', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):
    list_display = ['invoice', 'tmc', 'quantity', 'unit_price', 'total_amount']
    list_filter = ['invoice__status', 'invoice__invoice_date']
    search_fields = ['invoice__number', 'tmc__name', 'tmc__code']
    ordering = ['invoice', 'tmc']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['invoice', 'amount', 'payment_type', 'payment_date', 'status']
    list_filter = ['payment_type', 'status', 'payment_date', 'created_at']
    search_fields = ['invoice__number', 'reference_number']
    ordering = ['-payment_date', '-created_at']


@admin.register(PaymentSchedule)
class PaymentScheduleAdmin(admin.ModelAdmin):
    list_display = ['invoice', 'due_date', 'amount', 'is_paid', 'paid_amount']
    list_filter = ['is_paid', 'due_date']
    search_fields = ['invoice__number']
    ordering = ['due_date']


# Deliveries Admin
@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ['number', 'delivery_type', 'contractor', 'smr', 'planned_date', 'actual_date', 'status', 'total_amount']
    list_filter = ['delivery_type', 'status', 'planned_date', 'smr', 'created_at']
    search_fields = ['number', 'contractor__name', 'smr__name']
    ordering = ['-planned_date', '-created_at']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'planned_date'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('number', 'delivery_type', 'contractor', 'smr')
        }),
        ('Склады', {
            'fields': ('warehouse_from', 'warehouse_to')
        }),
        ('Сроки', {
            'fields': ('planned_date', 'actual_date')
        }),
        ('Статус', {
            'fields': ('status',)
        }),
        ('Транспорт', {
            'fields': ('vehicle_info', 'driver_info')
        }),
        ('Дополнительно', {
            'fields': ('notes', 'total_amount')
        }),
        ('Системные поля', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(DeliveryItem)
class DeliveryItemAdmin(admin.ModelAdmin):
    list_display = ['delivery', 'tmc', 'quantity', 'unit_price', 'total_amount']
    list_filter = ['delivery__delivery_type', 'delivery__status']
    search_fields = ['delivery__number', 'tmc__name', 'tmc__code']
    ordering = ['delivery', 'tmc']


@admin.register(UPD)
class UPDAdmin(admin.ModelAdmin):
    list_display = ['number', 'delivery', 'contractor', 'smr', 'document_date', 'status', 'total_amount']
    list_filter = ['status', 'document_date', 'smr', 'created_at']
    search_fields = ['number', 'contractor__name', 'delivery__number', 'smr__name']
    ordering = ['-document_date', '-created_at']
    readonly_fields = ['created_at']
    date_hierarchy = 'document_date'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('number', 'delivery', 'contractor', 'smr')
        }),
        ('Даты', {
            'fields': ('document_date', 'shipment_date')
        }),
        ('Статус', {
            'fields': ('status',)
        }),
        ('Суммы', {
            'fields': ('subtotal', 'vat_amount', 'total_amount')
        }),
        ('Дополнительно', {
            'fields': ('notes', 'file')
        }),
        ('Системные поля', {
            'fields': ('created_by', 'created_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(UPDItem)
class UPDItemAdmin(admin.ModelAdmin):
    list_display = ['upd', 'tmc', 'quantity', 'unit_price', 'total_amount']
    list_filter = ['upd__status', 'upd__document_date']
    search_fields = ['upd__number', 'tmc__name', 'tmc__code']
    ordering = ['upd', 'tmc']


# Reporting Admin
@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['name', 'report_type', 'status', 'created_by', 'created_at', 'generated_at']
    list_filter = ['report_type', 'status', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'generated_at']


@admin.register(Dashboard)
class DashboardAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_default', 'is_active', 'created_by', 'created_at']
    list_filter = ['is_default', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['name']


@admin.register(DashboardWidget)
class DashboardWidgetAdmin(admin.ModelAdmin):
    list_display = ['dashboard', 'name', 'widget_type', 'position', 'size', 'is_active']
    list_filter = ['widget_type', 'size', 'is_active']
    search_fields = ['dashboard__name', 'name']
    ordering = ['dashboard', 'position']


@admin.register(ReportSchedule)
class ReportScheduleAdmin(admin.ModelAdmin):
    list_display = ['name', 'report', 'frequency', 'start_date', 'end_date', 'status']
    list_filter = ['frequency', 'status', 'start_date', 'created_at']
    search_fields = ['name', 'report__name']
    ordering = ['-created_at']


@admin.register(ReportExecution)
class ReportExecutionAdmin(admin.ModelAdmin):
    list_display = ['report', 'status', 'started_at', 'completed_at', 'duration']
    list_filter = ['status', 'started_at']
    search_fields = ['report__name']
    ordering = ['-started_at']


# Notifications Admin
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'notification_type', 'priority', 'title', 'is_read', 'is_sent', 'created_at']
    list_filter = ['notification_type', 'priority', 'is_read', 'is_sent', 'created_at']
    search_fields = ['recipient__username', 'title', 'message']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'read_at', 'sent_at']


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'notification_type', 'is_active', 'created_at']
    list_filter = ['notification_type', 'is_active', 'created_at']
    search_fields = ['name', 'subject', 'message']
    ordering = ['name']


@admin.register(NotificationRule)
class NotificationRuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'event', 'template', 'is_active', 'created_at']
    list_filter = ['event', 'is_active', 'created_at']
    search_fields = ['name', 'template__name']
    ordering = ['name']


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ['notification', 'channel', 'status', 'sent_at', 'delivered_at']
    list_filter = ['channel', 'status', 'sent_at']
    search_fields = ['notification__title', 'error_message']
    ordering = ['-sent_at']


@admin.register(UserNotificationSettings)
class UserNotificationSettingsAdmin(admin.ModelAdmin):
    list_display = ['user', 'email_enabled', 'web_enabled', 'frequency']
    list_filter = ['email_enabled', 'web_enabled', 'frequency']
    search_fields = ['user__username', 'user__email']
    ordering = ['user__username']


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['event_type', 'title', 'user', 'priority', 'created_at']
    list_filter = ['event_type', 'priority', 'created_at', 'user']
    search_fields = ['title', 'description', 'user__username']
    ordering = ['-created_at']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('event_type', 'title', 'description', 'priority')
        }),
        ('Пользователь и объект', {
            'fields': ('user', 'content_type', 'object_id')
        }),
        ('Дополнительно', {
            'fields': ('metadata',)
        }),
        ('Системная информация', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        """Запрещаем ручное создание записей журнала"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Запрещаем редактирование записей журнала"""
        return False


@admin.register(RequestItemDocument)
class RequestItemDocumentAdmin(admin.ModelAdmin):
    list_display = ['item', 'document_type', 'title', 'uploaded_by', 'uploaded_at']
    list_filter = ['document_type', 'uploaded_at', 'uploaded_by']
    search_fields = ['title', 'item__tmc__name', 'item__request__number']
    ordering = ['-uploaded_at']
    readonly_fields = ['uploaded_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('item', 'document_type', 'title', 'file')
        }),
        ('Дополнительно', {
            'fields': ('notes',)
        }),
        ('Системная информация', {
            'fields': ('uploaded_by', 'uploaded_at'),
            'classes': ('collapse',)
        }),
    )