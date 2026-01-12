from django.contrib import admin
from .models import TechnicalDocument, Drawing, Specification, SpecificationItem, QualityControl, ProjectP, ProjectSection, StructuralElement, ElementMaterial


@admin.register(ProjectP)
class ProjectPAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'smr', 'created_by', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name', 'description', 'smr__name']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'description', 'status')
        }),
        ('Связи', {
            'fields': ('smr', 'project_documentation', 'working_documentation', 'executive_documentation', 'permit_documentation'),
            'classes': ('collapse',)
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ProjectSection)
class ProjectSectionAdmin(admin.ModelAdmin):
    list_display = ['name', 'project', 'order', 'created_at']
    list_filter = ['project', 'created_at']
    search_fields = ['name', 'description', 'project__name']
    ordering = ['project', 'order', 'name']
    date_hierarchy = 'created_at'


@admin.register(StructuralElement)
class StructuralElementAdmin(admin.ModelAdmin):
    list_display = ['name', 'section', 'category', 'axis_info', 'elevation_info', 'order']
    list_filter = ['section', 'category', 'created_at']
    search_fields = ['name', 'description', 'section__name', 'category']
    ordering = ['section', 'order', 'name']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('section', 'category', 'name', 'description', 'order')
        }),
        ('Координаты', {
            'fields': ('axis_from', 'axis_to', 'elevation_from', 'elevation_to'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ElementMaterial)
class ElementMaterialAdmin(admin.ModelAdmin):
    list_display = ['name', 'element', 'unit', 'quantity', 'order']
    list_filter = ['element', 'unit', 'created_at']
    search_fields = ['name', 'description', 'element__name']
    ordering = ['element', 'order', 'name']
    date_hierarchy = 'created_at'


@admin.register(TechnicalDocument)
class TechnicalDocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'document_type', 'project', 'version', 'status', 'created_by', 'created_at']
    list_filter = ['document_type', 'status', 'created_at', 'project']
    search_fields = ['title', 'description', 'project__name']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'


@admin.register(Drawing)
class DrawingAdmin(admin.ModelAdmin):
    list_display = ['drawing_number', 'title', 'drawing_type', 'project', 'revision', 'scale', 'created_by']
    list_filter = ['drawing_type', 'created_at', 'project']
    search_fields = ['drawing_number', 'title', 'description']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'


@admin.register(Specification)
class SpecificationAdmin(admin.ModelAdmin):
    list_display = ['title', 'specification_type', 'project', 'created_by', 'created_at']
    list_filter = ['specification_type', 'created_at', 'project']
    search_fields = ['title', 'description', 'project__name']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'


@admin.register(SpecificationItem)
class SpecificationItemAdmin(admin.ModelAdmin):
    list_display = ['specification', 'name', 'unit', 'quantity', 'price', 'total_price']
    list_filter = ['specification', 'unit']
    search_fields = ['name', 'description', 'specification__title']
    ordering = ['specification', 'name']


@admin.register(QualityControl)
class QualityControlAdmin(admin.ModelAdmin):
    list_display = ['title', 'qc_type', 'project', 'status', 'planned_date', 'actual_date', 'inspector']
    list_filter = ['qc_type', 'status', 'planned_date', 'project']
    search_fields = ['title', 'description', 'project__name']
    ordering = ['-planned_date']
    date_hierarchy = 'planned_date'
