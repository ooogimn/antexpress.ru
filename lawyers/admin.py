from django.contrib import admin
from .models import Contract, ContractDocument, Correspondence, Claim, LegalDocument, LegalCase, SupplementaryAgreement


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = ['contract_number', 'title', 'counterparty', 'contract_type', 'status', 'start_date', 'amount', 'smr', 'created_by']
    list_filter = ['contract_type', 'status', 'start_date', 'created_at', 'smr']
    search_fields = ['contract_number', 'title', 'counterparty', 'counterparty_inn']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'start_date'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'contract_type', 'contract_number', 'status')
        }),
        ('Контрагент', {
            'fields': ('counterparty', 'counterparty_inn', 'counterparty_kpp')
        }),
        ('Сроки и сумма', {
            'fields': ('start_date', 'end_date', 'amount', 'currency', 'tax_rate')
        }),
        ('Описание', {
            'fields': ('description', 'terms', 'notes')
        }),
        ('Файл договора', {
            'fields': ('contract_file',)
        }),
        ('Связи', {
            'fields': ('smr',)
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ContractDocument)
class ContractDocumentAdmin(admin.ModelAdmin):
    list_display = ['contract', 'title', 'document_type', 'version', 'upload_date', 'uploaded_by', 'smr']
    list_filter = ['document_type', 'upload_date', 'smr']
    search_fields = ['title', 'contract__contract_number', 'contract__title']
    readonly_fields = ['upload_date']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('contract', 'document_type', 'title', 'version')
        }),
        ('Файл', {
            'fields': ('file',)
        }),
        ('Связи', {
            'fields': ('smr',)
        }),
        ('Системная информация', {
            'fields': ('uploaded_by', 'upload_date'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Correspondence)
class CorrespondenceAdmin(admin.ModelAdmin):
    list_display = ['subject', 'counterparty', 'correspondence_type', 'direction', 'priority', 'status', 'date_received', 'smr']
    list_filter = ['correspondence_type', 'direction', 'priority', 'status', 'date_received', 'smr']
    search_fields = ['subject', 'counterparty', 'content']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('subject', 'correspondence_type', 'direction', 'priority', 'status')
        }),
        ('Контрагент и связи', {
            'fields': ('counterparty', 'contract', 'smr')
        }),
        ('Содержание', {
            'fields': ('content', 'attachments')
        }),
        ('Даты', {
            'fields': ('date_received', 'created_at')
        }),
        ('Системная информация', {
            'fields': ('created_by',),
            'classes': ('collapse',)
        }),
    )


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ['title', 'counterparty', 'claim_type', 'status', 'claim_date', 'amount', 'due_date', 'smr']
    list_filter = ['claim_type', 'status', 'claim_date', 'smr']
    search_fields = ['title', 'counterparty', 'description']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'claim_date'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'claim_type', 'status')
        }),
        ('Контрагент и связи', {
            'fields': ('counterparty', 'contract', 'smr')
        }),
        ('Даты и сумма', {
            'fields': ('claim_date', 'due_date', 'amount', 'currency', 'tax_rate')
        }),
        ('Содержание претензии', {
            'fields': ('description', 'requirements', 'evidence')
        }),
        ('Ответ', {
            'fields': ('response', 'response_date')
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(LegalDocument)
class LegalDocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'version', 'is_active', 'is_template', 'smr', 'created_by', 'created_at']
    list_filter = ['category', 'is_active', 'is_template', 'created_at', 'smr']
    search_fields = ['title', 'description', 'tags']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'category', 'description')
        }),
        ('Файл', {
            'fields': ('file', 'version')
        }),
        ('Настройки', {
            'fields': ('is_active', 'is_template', 'tags')
        }),
        ('Связи', {
            'fields': ('smr',)
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(LegalCase)
class LegalCaseAdmin(admin.ModelAdmin):
    list_display = ['case_number', 'title', 'case_type', 'counterparty', 'status', 'start_date', 'court', 'smr']
    list_filter = ['case_type', 'status', 'start_date', 'smr']
    search_fields = ['case_number', 'title', 'counterparty', 'court']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'start_date'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'case_type', 'case_number', 'status')
        }),
        ('Участники и связи', {
            'fields': ('counterparty', 'contract', 'claim', 'smr')
        }),
        ('Сроки', {
            'fields': ('start_date', 'end_date')
        }),
        ('Судебная информация', {
            'fields': ('court', 'judge')
        }),
        ('Описание и результат', {
            'fields': ('description', 'result', 'notes')
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(SupplementaryAgreement)
class SupplementaryAgreementAdmin(admin.ModelAdmin):
    list_display = ['agreement_number', 'contract', 'title', 'effective_date', 'status', 'amount_change', 'created_by']
    list_filter = ['status', 'effective_date', 'created_at', 'smr']
    search_fields = ['agreement_number', 'title', 'contract__contract_number', 'changes_description']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'effective_date'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('contract', 'agreement_number', 'title', 'status')
        }),
        ('Сроки действия', {
            'fields': ('effective_date', 'expiration_date')
        }),
        ('Описание изменений', {
            'fields': ('changes_description', 'changes_summary')
        }),
        ('Финансовые изменения', {
            'fields': ('amount_change', 'new_total_amount')
        }),
        ('Файл ДС', {
            'fields': ('agreement_file',)
        }),
        ('Связи', {
            'fields': ('smr',)
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
