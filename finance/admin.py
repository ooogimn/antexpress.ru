from django.contrib import admin
from .models import Budget, Invoice, Payment, Expense, KSDocument


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ['name', 'project', 'total_amount', 'spent_amount', 'remaining_amount', 'spent_percentage', 'created_by']
    list_filter = ['project', 'created_at']
    search_fields = ['name', 'project__name', 'description']
    ordering = ['-created_at']
    readonly_fields = ['spent_percentage', 'remaining_amount']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['number', 'organization', 'project', 'amount', 'total_amount', 'status', 'issue_date', 'due_date']
    list_filter = ['status', 'issue_date', 'due_date', 'organization']
    search_fields = ['number', 'organization__name', 'project__name', 'description']
    ordering = ['-issue_date']
    date_hierarchy = 'issue_date'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['payment_type', 'payment_method', 'amount', 'payment_date', 'invoice', 'created_by']
    list_filter = ['payment_type', 'payment_method', 'payment_date']
    search_fields = ['description', 'reference_number', 'invoice__number']
    ordering = ['-payment_date']
    date_hierarchy = 'payment_date'


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['project', 'category', 'description', 'amount', 'expense_date', 'approved_by', 'created_by']
    list_filter = ['category', 'expense_date', 'project']
    search_fields = ['description', 'receipt_number', 'project__name']
    ordering = ['-expense_date']
    date_hierarchy = 'expense_date'


@admin.register(KSDocument)
class KSDocumentAdmin(admin.ModelAdmin):
    list_display = ['document_type', 'number', 'project', 'organization', 'contract_amount', 'completed_amount', 'status', 'preparation_date']
    list_filter = ['document_type', 'status', 'preparation_date', 'project', 'organization']
    search_fields = ['number', 'project__name', 'organization__name', 'description']
    ordering = ['-preparation_date']
    date_hierarchy = 'preparation_date'
    readonly_fields = ['remaining_amount', 'completion_percentage', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('document_type', 'number', 'project', 'work_order', 'organization', 'contract')
        }),
        ('Финансовые показатели', {
            'fields': ('contract_amount', 'completed_amount', 'tax_amount', 'total_amount')
        }),
        ('Даты', {
            'fields': ('preparation_date', 'submission_date', 'approval_date')
        }),
        ('Содержание', {
            'fields': ('status', 'description', 'scope_of_work', 'notes')
        }),
        ('Утверждение', {
            'fields': ('approved_by', 'rejection_reason')
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
