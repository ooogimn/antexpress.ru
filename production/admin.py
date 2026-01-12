from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.urls import reverse
from .models import (СМР, Section, Subsection, WorkType, WorkSubtype, Work, WorkMaterial,
                     WorkOrder, MaterialRequest, MaterialConsumption, WorkProgress, ProjectMedia, ProjectProgress)


# Inline классы для работ и материалов
class WorkForWorkTypeInline(admin.TabularInline):
    """Inline для работ в видах работ"""
    model = Work
    fk_name = 'work_type'
    extra = 1
    fields = [
        'name', 'quantity', 'unit',
        'cost_price_with_vat', 'actual_price_with_vat', 
        'calculated_price_with_vat', 'client_price_with_vat',
        'get_total_cost_display'
    ]
    readonly_fields = ['get_total_cost_display']
    verbose_name = "Работа"
    verbose_name_plural = "Работы (напрямую в виде работ)"
    classes = ['collapse']
    show_change_link = True
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(work_subtype__isnull=True)
    
    def get_total_cost_display(self, obj):
        """Отображение общей стоимости работы"""
        if obj.pk:
            total_cost = obj.get_total_cost('cost_price')
            total_client = obj.get_total_cost('client_price')
            return format_html(
                '<div style="font-size: 11px;">'
                'Себест.: {:.2f}<br/>'
                'Клиент.: {:.2f}'
                '</div>',
                total_cost, total_client
            )
        return "-"
    get_total_cost_display.short_description = 'Общая стоимость'


class WorkForWorkSubtypeInline(admin.TabularInline):
    """Inline для работ в подвидах работ"""
    model = Work
    fk_name = 'work_subtype'
    extra = 1
    fields = [
        'name', 'quantity', 'unit',
        'cost_price_with_vat', 'actual_price_with_vat', 
        'calculated_price_with_vat', 'client_price_with_vat',
        'get_total_cost_display'
    ]
    readonly_fields = ['get_total_cost_display']
    verbose_name = "Работа"
    verbose_name_plural = "Работы"
    classes = ['collapse']
    show_change_link = True
    
    def get_total_cost_display(self, obj):
        """Отображение общей стоимости работы"""
        if obj.pk:
            total_cost = obj.get_total_cost('cost_price')
            total_client = obj.get_total_cost('client_price')
            return format_html(
                '<div style="font-size: 11px;">'
                'Себест.: {:.2f}<br/>'
                'Клиент.: {:.2f}'
                '</div>',
                total_cost, total_client
            )
        return "-"
    get_total_cost_display.short_description = 'Общая стоимость'


class WorkMaterialForWorkTypeInline(admin.TabularInline):
    """Inline для материалов в видах работ"""
    model = WorkMaterial
    fk_name = 'work_type'
    extra = 1
    fields = [
        'name', 'quantity', 'unit',
        'cost_price_with_vat', 'actual_price_with_vat', 
        'calculated_price_with_vat', 'client_price_with_vat',
        'get_total_cost_display'
    ]
    readonly_fields = ['get_total_cost_display']
    verbose_name = "Материал"
    verbose_name_plural = "Материалы (напрямую в виде работ)"
    classes = ['collapse']
    show_change_link = True
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(work_subtype__isnull=True)
    
    def get_total_cost_display(self, obj):
        """Отображение общей стоимости материала"""
        if obj.pk:
            total_cost = obj.get_total_cost('cost_price')
            total_client = obj.get_total_cost('client_price')
            return format_html(
                '<div style="font-size: 11px;">'
                'Себест.: {:.2f}<br/>'
                'Клиент.: {:.2f}'
                '</div>',
                total_cost, total_client
            )
        return "-"
    get_total_cost_display.short_description = 'Общая стоимость'


class WorkMaterialForWorkSubtypeInline(admin.TabularInline):
    """Inline для материалов в подвидах работ"""
    model = WorkMaterial
    fk_name = 'work_subtype'
    extra = 1
    fields = [
        'name', 'quantity', 'unit',
        'cost_price_with_vat', 'actual_price_with_vat', 
        'calculated_price_with_vat', 'client_price_with_vat',
        'get_total_cost_display'
    ]
    readonly_fields = ['get_total_cost_display']
    verbose_name = "Материал"
    verbose_name_plural = "Материалы"
    classes = ['collapse']
    show_change_link = True
    
    def get_total_cost_display(self, obj):
        """Отображение общей стоимости материала"""
        if obj.pk:
            total_cost = obj.get_total_cost('cost_price')
            total_client = obj.get_total_cost('client_price')
            return format_html(
                '<div style="font-size: 11px;">'
                'Себест.: {:.2f}<br/>'
                'Клиент.: {:.2f}'
                '</div>',
                total_cost, total_client
            )
        return "-"
    get_total_cost_display.short_description = 'Общая стоимость'


class WorkSubtypeInline(admin.TabularInline):
    """Inline для подвидов работ в видах работ"""
    model = WorkSubtype
    extra = 0
    fields = ['name', 'description', 'unit', 'order']
    verbose_name = "Подвид работ"
    verbose_name_plural = "Подвиды работ"
    show_change_link = True
    classes = ['collapse']


# Альтернативные Stacked inline для детального редактирования
class WorkDetailedInline(admin.StackedInline):
    """Детальный inline для работ с полными полями"""
    model = Work
    extra = 0
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'description', 'quantity', 'unit')
        }),
        ('Расценки с НДС', {
            'fields': ('cost_price_with_vat', 'actual_price_with_vat', 'calculated_price_with_vat', 'client_price_with_vat'),
            'classes': ('collapse',)
        }),
        ('Расценки без НДС', {
            'fields': ('cost_price_without_vat', 'actual_price_without_vat', 'calculated_price_without_vat', 'client_price_without_vat'),
            'classes': ('collapse',)
        }),
    )
    verbose_name = "Работа (детально)"
    verbose_name_plural = "Работы (детально)"
    classes = ['collapse']


class WorkMaterialDetailedInline(admin.StackedInline):
    """Детальный inline для материалов с полными полями"""
    model = WorkMaterial
    extra = 0
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'description', 'quantity', 'unit')
        }),
        ('Цены с НДС', {
            'fields': ('cost_price_with_vat', 'actual_price_with_vat', 'calculated_price_with_vat', 'client_price_with_vat'),
            'classes': ('collapse',)
        }),
        ('Цены без НДС', {
            'fields': ('cost_price_without_vat', 'actual_price_without_vat', 'calculated_price_without_vat', 'client_price_without_vat'),
            'classes': ('collapse',)
        }),
    )
    verbose_name = "Материал (детально)"
    verbose_name_plural = "Материалы (детально)"
    classes = ['collapse']


@admin.register(СМР)
class СМРAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'start_date', 'end_date', 'status', 'manager', 'display_structure_counts', 'display_costs']
    list_filter = ['status', 'start_date', 'end_date', 'created_at']
    search_fields = ['name', 'address', 'description']
    ordering = ['-start_date']
    date_hierarchy = 'start_date'
    readonly_fields = ['display_cost_breakdown']
    
    def display_costs(self, obj):
        """Отображение стоимостей проекта"""
        costs = obj.get_all_costs()
        return format_html(
            '<div style="font-size: 11px;">'
            'Себестоимость: {} руб.<br/>'
            'Факт: {} руб.<br/>'
            'Расчётная: {} руб.<br/>'
            'Клиентская: {} руб.'
            '</div>',
            f"{costs['cost_price']:.2f}",
            f"{costs['actual_price']:.2f}", 
            f"{costs['calculated_price']:.2f}",
            f"{costs['client_price']:.2f}"
        )
    display_costs.short_description = 'Общие стоимости'
    
    def display_structure_counts(self, obj):
        """Отображение количества разделов и подразделов"""
        sections_count = obj.sections.count()
        subsections_count = sum(section.subsections.count() for section in obj.sections.all())
        return format_html(
            '<div style="font-size: 11px; text-align: center;">'
            '<strong>Разделы:</strong> {}<br/>'
            '<strong>Подразделы:</strong> {}'
            '</div>',
            sections_count,
            subsections_count
        )
    display_structure_counts.short_description = 'Структура'
    
    def display_cost_breakdown(self, obj):
        """Детальная разбивка стоимостей"""
        if not obj.pk:
            return "Сохраните объект для просмотра разбивки стоимостей"
        
        costs = obj.get_all_costs()
        html = [
            '<h3>Общие стоимости проекта СМР</h3>',
            '<table style="border-collapse: collapse; width: 100%;">',
            '<tr style="background: #f0f0f0;">',
            '<th style="border: 1px solid #ddd; padding: 8px;">Тип расценки</th>',
            '<th style="border: 1px solid #ddd; padding: 8px;">Стоимость (руб.)</th>',
            '</tr>',
        ]
        
        cost_labels = {
            'cost_price': 'Себестоимость',
            'actual_price': 'Факт',
            'calculated_price': 'Расчётная',
            'client_price': 'Клиентская'
        }
        
        for key, value in costs.items():
            html.append(
                f'<tr><td style="border: 1px solid #ddd; padding: 8px;">{cost_labels[key]}</td>'
                f'<td style="border: 1px solid #ddd; padding: 8px; text-align: right;">{value:,.2f}</td></tr>'
            )
        
        html.append('</table>')
        return mark_safe(''.join(html))
    display_cost_breakdown.short_description = 'Разбивка стоимостей'


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ['name', 'project', 'order', 'display_structure_counts', 'display_costs', 'created_at']
    list_filter = ['project', 'created_at']
    search_fields = ['name', 'description', 'project__name']
    ordering = ['project', 'order', 'name']
    readonly_fields = ['display_cost_breakdown']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('project')
    
    def display_costs(self, obj):
        """Отображение стоимостей раздела"""
        costs = obj.get_all_costs()
        return format_html(
            '<div style="font-size: 10px;">'
            'Себестоимость: {}<br/>'
            'Факт: {}<br/>'
            'Расчётная: {}<br/>'
            'Клиентская: {}'
            '</div>',
            f"{costs['cost_price']:,.2f}",
            f"{costs['actual_price']:,.2f}",
            f"{costs['calculated_price']:,.2f}",
            f"{costs['client_price']:,.2f}"
        )
    display_costs.short_description = 'Общие стоимости'
    
    def display_structure_counts(self, obj):
        """Отображение количества подразделов и видов работ"""
        subsections_count = obj.subsections.count()
        work_types_count = obj.work_types.count()
        # Подсчитываем подвиды работ во всех видах работ раздела
        subwork_types_count = sum(wt.subwork_types.count() for wt in obj.work_types.all())
        # Добавляем подвиды работ из подразделов
        for subsection in obj.subsections.all():
            for wt in subsection.work_types.all():
                subwork_types_count += wt.subwork_types.count()
        
        return format_html(
            '<div style="font-size: 10px; text-align: center;">'
            '<span title="Подразделы"><strong>ПР:</strong> {}</span><br/>'
            '<span title="Виды работ"><strong>ВР:</strong> {}</span><br/>'
            '<span title="Подвиды работ"><strong>ПВР:</strong> {}</span>'
            '</div>',
            subsections_count,
            work_types_count,
            subwork_types_count
        )
    display_structure_counts.short_description = 'Структура'
    
    def display_cost_breakdown(self, obj):
        """Детальная разбивка стоимостей раздела"""
        if not obj.pk:
            return "Сохраните объект для просмотра разбивки стоимостей"
        
        costs = obj.get_all_costs()
        html = [
            f'<h3>Стоимости раздела "{obj.name}"</h3>',
            '<table style="border-collapse: collapse; width: 100%;">',
            '<tr style="background: #f0f0f0;">',
            '<th style="border: 1px solid #ddd; padding: 8px;">Тип расценки</th>',
            '<th style="border: 1px solid #ddd; padding: 8px;">Стоимость (руб.)</th>',
            '</tr>',
        ]
        
        cost_labels = {
            'cost_price': 'Себестоимость',
            'actual_price': 'Факт',
            'calculated_price': 'Расчётная',
            'client_price': 'Клиентская'
        }
        
        for key, value in costs.items():
            html.append(
                f'<tr><td style="border: 1px solid #ddd; padding: 8px;">{cost_labels[key]}</td>'
                f'<td style="border: 1px solid #ddd; padding: 8px; text-align: right;">{value:,.2f}</td></tr>'
            )
        
        html.append('</table>')
        return mark_safe(''.join(html))
    display_cost_breakdown.short_description = 'Разбивка стоимостей'


@admin.register(Subsection)
class SubsectionAdmin(admin.ModelAdmin):
    list_display = ['name', 'section', 'order', 'display_structure_counts', 'display_costs', 'created_at']
    list_filter = ['section__project', 'section', 'created_at']
    search_fields = ['name', 'description', 'section__name', 'section__project__name']
    ordering = ['section', 'order', 'name']
    readonly_fields = ['display_cost_breakdown']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('section', 'section__project')
    
    def display_costs(self, obj):
        """Отображение стоимостей подраздела"""
        costs = obj.get_all_costs()
        return format_html(
            '<div style="font-size: 10px;">'
            'Себестоимость: {}<br/>'
            'Факт: {}<br/>'
            'Расчётная: {}<br/>'
            'Клиентская: {}'
            '</div>',
            f"{costs['cost_price']:,.2f}",
            f"{costs['actual_price']:,.2f}",
            f"{costs['calculated_price']:,.2f}",
            f"{costs['client_price']:,.2f}"
        )
    display_costs.short_description = 'Общие стоимости'
    
    def display_structure_counts(self, obj):
        """Отображение количества видов работ и подвидов работ"""
        work_types_count = obj.work_types.count()
        subwork_types_count = sum(wt.subwork_types.count() for wt in obj.work_types.all())
        
        return format_html(
            '<div style="font-size: 10px; text-align: center;">'
            '<span title="Виды работ"><strong>ВР:</strong> {}</span><br/>'
            '<span title="Подвиды работ"><strong>ПВР:</strong> {}</span>'
            '</div>',
            work_types_count,
            subwork_types_count
        )
    display_structure_counts.short_description = 'Структура'
    
    def display_cost_breakdown(self, obj):
        """Детальная разбивка стоимостей подраздела"""
        if not obj.pk:
            return "Сохраните объект для просмотра разбивки стоимостей"
        
        costs = obj.get_all_costs()
        html = [
            f'<h3>Стоимости подраздела "{obj.name}"</h3>',
            '<table style="border-collapse: collapse; width: 100%;">',
            '<tr style="background: #f0f0f0;">',
            '<th style="border: 1px solid #ddd; padding: 8px;">Тип расценки</th>',
            '<th style="border: 1px solid #ddd; padding: 8px;">Стоимость (руб.)</th>',
            '</tr>',
        ]
        
        cost_labels = {
            'cost_price': 'Себестоимость',
            'actual_price': 'Факт',
            'calculated_price': 'Расчётная',
            'client_price': 'Клиентская'
        }
        
        for key, value in costs.items():
            html.append(
                f'<tr><td style="border: 1px solid #ddd; padding: 8px;">{cost_labels[key]}</td>'
                f'<td style="border: 1px solid #ddd; padding: 8px; text-align: right;">{value:,.2f}</td></tr>'
            )
        
        html.append('</table>')
        return mark_safe(''.join(html))
    display_cost_breakdown.short_description = 'Разбивка стоимостей'


@admin.register(WorkType)
class WorkTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'get_parent', 'unit', 'order', 'axis_info', 'elevation_display', 'display_structure_counts', 'display_costs', 'created_at']
    list_filter = ['section__project', 'subsection__section__project', 'unit', 'created_at']
    search_fields = ['name', 'description', 'section__name', 'subsection__name', 'axis_from', 'axis_to']
    ordering = ['order', 'name']
    readonly_fields = ['display_cost_breakdown']
    inlines = [WorkSubtypeInline, WorkForWorkTypeInline, WorkMaterialForWorkTypeInline]
    fieldsets = (
        ('Основная информация', {
            'fields': ('section', 'subsection', 'name', 'description', 'unit', 'order')
        }),
        ('Привязка к осям и отметкам', {
            'fields': ('axis_from', 'axis_to', 'elevation'),
            'description': 'Укажите привязку к осям здания и отметкам'
        }),
        ('Стоимости', {
            'fields': ('display_cost_breakdown',),
            'classes': ('collapse',),
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('section', 'section__project', 'subsection', 'subsection__section', 'subsection__section__project')
    
    def get_parent(self, obj):
        """Получить родительский элемент"""
        if obj.subsection:
            return f"Подраздел: {obj.subsection.name}"
        elif obj.section:
            return f"Раздел: {obj.section.name}"
        return "Не указано"
    get_parent.short_description = 'Принадлежность'
    
    def display_costs(self, obj):
        """Отображение стоимостей вида работ"""
        costs = obj.get_all_costs()
        return format_html(
            '<div style="font-size: 10px;">'
            'Себестоимость: {}<br/>'
            'Факт: {}<br/>'
            'Расчётная: {}<br/>'
            'Клиентская: {}'
            '</div>',
            f"{costs['cost_price']:,.2f}",
            f"{costs['actual_price']:,.2f}",
            f"{costs['calculated_price']:,.2f}",
            f"{costs['client_price']:,.2f}"
        )
    display_costs.short_description = 'Общие стоимости'
    
    def display_structure_counts(self, obj):
        """Отображение количества подвидов работ, работ и материалов"""
        subwork_types_count = obj.subwork_types.count()
        works_count = obj.works.count()
        materials_count = obj.materials.count()
        
        return format_html(
            '<div style="font-size: 9px; text-align: center;">'
            '<span title="Подвиды работ"><strong>ПВР:</strong> {}</span><br/>'
            '<span title="Работы"><strong>Раб:</strong> {}</span><br/>'
            '<span title="Материалы"><strong>Мат:</strong> {}</span>'
            '</div>',
            subwork_types_count,
            works_count,
            materials_count
        )
    display_structure_counts.short_description = 'Содержимое'
    
    def display_cost_breakdown(self, obj):
        """Детальная разбивка стоимостей вида работ"""
        if not obj.pk:
            return "Сохраните объект для просмотра разбивки стоимостей"
        
        costs = obj.get_all_costs()
        html = [
            f'<h3>Стоимости вида работ "{obj.name}"</h3>',
            '<table style="border-collapse: collapse; width: 100%;">',
            '<tr style="background: #f0f0f0;">',
            '<th style="border: 1px solid #ddd; padding: 8px;">Тип расценки</th>',
            '<th style="border: 1px solid #ddd; padding: 8px;">Стоимость (руб.)</th>',
            '</tr>',
        ]
        
        cost_labels = {
            'cost_price': 'Себестоимость',
            'actual_price': 'Факт',
            'calculated_price': 'Расчётная',
            'client_price': 'Клиентская'
        }
        
        for key, value in costs.items():
            html.append(
                f'<tr><td style="border: 1px solid #ddd; padding: 8px;">{cost_labels[key]}</td>'
                f'<td style="border: 1px solid #ddd; padding: 8px; text-align: right;">{value:,.2f}</td></tr>'
            )
        
        html.append('</table>')
        return mark_safe(''.join(html))
    display_cost_breakdown.short_description = 'Разбивка стоимостей'


@admin.register(WorkSubtype)
class WorkSubtypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'work_type', 'unit', 'order', 'display_structure_counts', 'display_costs', 'created_at']
    list_filter = ['work_type__section__project', 'work_type__subsection__section__project', 'unit', 'created_at']
    search_fields = ['name', 'description', 'work_type__name']
    ordering = ['work_type', 'order', 'name']
    readonly_fields = ['display_cost_breakdown']
    inlines = [WorkForWorkSubtypeInline, WorkMaterialForWorkSubtypeInline]
    fieldsets = (
        ('Основная информация', {
            'fields': ('work_type', 'name', 'description', 'unit', 'order')
        }),
        ('Стоимости', {
            'fields': ('display_cost_breakdown',),
            'classes': ('collapse',),
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('work_type')
    
    def display_costs(self, obj):
        """Отображение стоимостей подвида работ"""
        costs = obj.get_all_costs()
        return format_html(
            '<div style="font-size: 10px;">'
            'Себестоимость: {}<br/>'
            'Факт: {}<br/>'
            'Расчётная: {}<br/>'
            'Клиентская: {}'
            '</div>',
            f"{costs['cost_price']:,.2f}",
            f"{costs['actual_price']:,.2f}",
            f"{costs['calculated_price']:,.2f}",
            f"{costs['client_price']:,.2f}"
        )
    display_costs.short_description = 'Общие стоимости'
    
    def display_structure_counts(self, obj):
        """Отображение количества работ и материалов"""
        works_count = obj.works.count()
        materials_count = obj.materials.count()
        
        return format_html(
            '<div style="font-size: 10px; text-align: center;">'
            '<span title="Работы"><strong>Раб:</strong> {}</span><br/>'
            '<span title="Материалы"><strong>Мат:</strong> {}</span>'
            '</div>',
            works_count,
            materials_count
        )
    display_structure_counts.short_description = 'Содержимое'
    
    def display_cost_breakdown(self, obj):
        """Детальная разбивка стоимостей подвида работ"""
        if not obj.pk:
            return "Сохраните объект для просмотра разбивки стоимостей"
        
        costs = obj.get_all_costs()
        html = [
            f'<h3>Стоимости подвида работ "{obj.name}"</h3>',
            '<table style="border-collapse: collapse; width: 100%;">',
            '<tr style="background: #f0f0f0;">',
            '<th style="border: 1px solid #ddd; padding: 8px;">Тип расценки</th>',
            '<th style="border: 1px solid #ddd; padding: 8px;">Стоимость (руб.)</th>',
            '</tr>',
        ]
        
        cost_labels = {
            'cost_price': 'Себестоимость',
            'actual_price': 'Факт',
            'calculated_price': 'Расчётная',
            'client_price': 'Клиентская'
        }
        
        for key, value in costs.items():
            html.append(
                f'<tr><td style="border: 1px solid #ddd; padding: 8px;">{cost_labels[key]}</td>'
                f'<td style="border: 1px solid #ddd; padding: 8px; text-align: right;">{value:,.2f}</td></tr>'
            )
        
        html.append('</table>')
        return mark_safe(''.join(html))
    display_cost_breakdown.short_description = 'Разбивка стоимостей'


@admin.register(Work)
class WorkAdmin(admin.ModelAdmin):
    list_display = ['name', 'get_parent', 'quantity', 'unit', 'display_costs_compact', 'created_at']
    list_filter = ['work_type__section__project', 'work_subtype__work_type__section__project', 'unit', 'created_at']
    search_fields = ['name', 'description', 'work_type__name', 'work_subtype__name']
    ordering = ['created_at']
    readonly_fields = ['total_cost_display']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('work_type', 'work_subtype', 'name', 'description', 'quantity', 'unit')
        }),
        ('Расценки с НДС', {
            'fields': ('cost_price_with_vat', 'actual_price_with_vat', 'calculated_price_with_vat', 'client_price_with_vat'),
        }),
        ('Расценки без НДС', {
            'fields': ('cost_price_without_vat', 'actual_price_without_vat', 'calculated_price_without_vat', 'client_price_without_vat'),
        }),
        ('Общие стоимости', {
            'fields': ('total_cost_display',),
            'classes': ('collapse',),
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('work_type', 'work_subtype')
    
    def get_parent(self, obj):
        """Получить родительский элемент"""
        if obj.work_subtype:
            return f"Подвид: {obj.work_subtype.name}"
        elif obj.work_type:
            return f"Вид: {obj.work_type.name}"
        return "Не указано"
    get_parent.short_description = 'Принадлежность'
    
    def display_costs_compact(self, obj):
        """Компактное отображение стоимостей"""
        cost_total = obj.get_total_cost('cost_price')
        actual_total = obj.get_total_cost('actual_price')
        calculated_total = obj.get_total_cost('calculated_price')
        client_total = obj.get_total_cost('client_price')
        return format_html(
            '<div style="font-size: 9px;">'
            'Себестоимость: {}<br/>'
            'Факт: {}<br/>'
            'Расчётная: {}<br/>'
            'Клиентская: {}'
            '</div>',
            f"{cost_total:,.2f}",
            f"{actual_total:,.2f}",
            f"{calculated_total:,.2f}",
            f"{client_total:,.2f}"
        )
    display_costs_compact.short_description = 'Общие стоимости'
    
    def total_cost_display(self, obj):
        """Отображение общих стоимостей работы"""
        if not obj.pk:
            return "Сохраните объект для просмотра стоимостей"
        
        html = [
            f'<h3>Общие стоимости работы "{obj.name}"</h3>',
            '<table style="border-collapse: collapse; width: 100%;">',
            '<tr style="background: #f0f0f0;">',
            '<th style="border: 1px solid #ddd; padding: 8px;">Тип расценки</th>',
            '<th style="border: 1px solid #ddd; padding: 8px;">Общая стоимость (руб.)</th>',
            '</tr>',
        ]
        
        cost_types = {
            'cost_price': 'Себестоимость',
            'actual_price': 'Факт',
            'calculated_price': 'Расчётная',
            'client_price': 'Клиентская'
        }
        
        for key, label in cost_types.items():
            total = obj.get_total_cost(key)
            html.append(
                f'<tr><td style="border: 1px solid #ddd; padding: 8px;">{label}</td>'
                f'<td style="border: 1px solid #ddd; padding: 8px; text-align: right;">{total:,.2f}</td></tr>'
            )
        
        html.append('</table>')
        return mark_safe(''.join(html))
    total_cost_display.short_description = 'Общие стоимости'


@admin.register(WorkMaterial)
class WorkMaterialAdmin(admin.ModelAdmin):
    list_display = ['name', 'get_parent', 'quantity', 'unit', 'display_costs_compact', 'created_at']
    list_filter = ['work_type__section__project', 'work_subtype__work_type__section__project', 'unit', 'created_at']
    search_fields = ['name', 'description', 'work_type__name', 'work_subtype__name']
    ordering = ['created_at']
    readonly_fields = ['total_cost_display']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('work_type', 'work_subtype', 'name', 'description', 'quantity', 'unit')
        }),
        ('Цены с НДС', {
            'fields': ('cost_price_with_vat', 'actual_price_with_vat', 'calculated_price_with_vat', 'client_price_with_vat'),
        }),
        ('Цены без НДС', {
            'fields': ('cost_price_without_vat', 'actual_price_without_vat', 'calculated_price_without_vat', 'client_price_without_vat'),
        }),
        ('Общие стоимости', {
            'fields': ('total_cost_display',),
            'classes': ('collapse',),
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('work_type', 'work_subtype')
    
    def get_parent(self, obj):
        """Получить родительский элемент"""
        if obj.work_subtype:
            return f"Подвид: {obj.work_subtype.name}"
        elif obj.work_type:
            return f"Вид: {obj.work_type.name}"
        return "Не указано"
    get_parent.short_description = 'Принадлежность'
    
    def display_costs_compact(self, obj):
        """Компактное отображение стоимостей"""
        cost_total = obj.get_total_cost('cost_price')
        actual_total = obj.get_total_cost('actual_price')
        calculated_total = obj.get_total_cost('calculated_price')
        client_total = obj.get_total_cost('client_price')
        return format_html(
            '<div style="font-size: 9px;">'
            'Себестоимость: {}<br/>'
            'Факт: {}<br/>'
            'Расчётная: {}<br/>'
            'Клиентская: {}'
            '</div>',
            f"{cost_total:,.2f}",
            f"{actual_total:,.2f}",
            f"{calculated_total:,.2f}",
            f"{client_total:,.2f}"
        )
    display_costs_compact.short_description = 'Общие стоимости'
    
    def total_cost_display(self, obj):
        """Отображение общих стоимостей материала"""
        if not obj.pk:
            return "Сохраните объект для просмотра стоимостей"
        
        html = [
            f'<h3>Общие стоимости материала "{obj.name}"</h3>',
            '<table style="border-collapse: collapse; width: 100%;">',
            '<tr style="background: #f0f0f0;">',
            '<th style="border: 1px solid #ddd; padding: 8px;">Тип цены</th>',
            '<th style="border: 1px solid #ddd; padding: 8px;">Общая стоимость (руб.)</th>',
            '</tr>',
        ]
        
        cost_types = {
            'cost_price': 'Себестоимость',
            'actual_price': 'Факт',
            'calculated_price': 'Расчётная',
            'client_price': 'Клиентская'
        }
        
        for key, label in cost_types.items():
            total = obj.get_total_cost(key)
            html.append(
                f'<tr><td style="border: 1px solid #ddd; padding: 8px;">{label}</td>'
                f'<td style="border: 1px solid #ddd; padding: 8px; text-align: right;">{total:,.2f}</td></tr>'
            )
        
        html.append('</table>')
        return mark_safe(''.join(html))
    total_cost_display.short_description = 'Общие стоимости'


@admin.register(WorkOrder)
class WorkOrderAdmin(admin.ModelAdmin):
    list_display = ['title', 'work_type', 'contractor', 'status', 'progress', 'planned_start', 'planned_end']
    list_filter = ['status', 'work_type__section__project', 'contractor', 'planned_start', 'planned_end']
    search_fields = ['title', 'description', 'work_type__name', 'work_type__section__project__name', 'contractor__name']
    ordering = ['-created_at']
    date_hierarchy = 'planned_start'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('work_type', 'work_type__section', 'work_type__section__project', 'contractor')


@admin.register(MaterialRequest)
class MaterialRequestAdmin(admin.ModelAdmin):
    list_display = ['material', 'work_order', 'quantity', 'warehouse', 'status', 'requested_by', 'requested_at', 'supply_request_link']
    list_filter = ['status', 'warehouse', 'requested_at']
    search_fields = ['material__name', 'work_order__title', 'requested_by__username']
    ordering = ['-requested_at']
    date_hierarchy = 'requested_at'
    readonly_fields = ['supply_request_link']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'description', 'work_order', 'material', 'quantity', 'warehouse')
        }),
        ('Статус и участники', {
            'fields': ('status', 'requested_by', 'approved_by', 'approved_at')
        }),
        ('Связи', {
            'fields': ('supply_request', 'supply_request_link'),
            'classes': ('collapse',)
        }),
        ('Дополнительно', {
            'fields': ('notes', 'requested_at')
        }),
    )
    
    actions = ['create_supply_request']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('material', 'work_order', 'warehouse', 'requested_by', 'supply_request')
    
    def supply_request_link(self, obj):
        """Ссылка на заявку на поставку"""
        if obj.supply_request:
            return format_html(
                '<a href="{}" target="_blank">{}</a>',
                reverse('admin:supply_supplyrequest_change', args=[obj.supply_request.id]),
                obj.supply_request.number
            )
        return "Не создана"
    supply_request_link.short_description = 'Заявка на поставку'
    
    def create_supply_request(self, request, queryset):
        """Создать заявки на поставку для выбранных заявок на материалы"""
        created_count = 0
        for material_request in queryset:
            if not material_request.supply_request:
                try:
                    supply_request = material_request.create_supply_request()
                    if supply_request:
                        created_count += 1
                except Exception as e:
                    self.message_user(request, f"Ошибка создания заявки на поставку для {material_request}: {e}", level='ERROR')
        
        if created_count > 0:
            self.message_user(request, f"Создано {created_count} заявок на поставку")
        else:
            self.message_user(request, "Все выбранные заявки уже имеют связанные заявки на поставку")
    
    create_supply_request.short_description = "Создать заявки на поставку"


@admin.register(MaterialConsumption)
class MaterialConsumptionAdmin(admin.ModelAdmin):
    list_display = ['material', 'work_type', 'quantity', 'consumed_by', 'consumed_at']
    list_filter = ['work_type__section__project', 'consumed_at']
    search_fields = ['material__name', 'work_type__name', 'consumed_by__username']
    ordering = ['-consumed_at']
    date_hierarchy = 'consumed_at'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('material', 'work_type', 'work_type__section', 'work_type__section__project', 'consumed_by')


@admin.register(WorkProgress)
class WorkProgressAdmin(admin.ModelAdmin):
    list_display = ['work_order', 'progress_percent', 'reported_by', 'reported_at']
    list_filter = ['progress_percent', 'reported_at']
    search_fields = ['work_order__title', 'description', 'reported_by__username']
    ordering = ['-reported_at']
    date_hierarchy = 'reported_at'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('work_order', 'reported_by')


@admin.register(ProjectMedia)
class ProjectMediaAdmin(admin.ModelAdmin):
    list_display = ['project', 'media_type', 'title', 'is_featured', 'order', 'created_by', 'created_at']
    list_filter = ['media_type', 'is_featured', 'created_at']
    search_fields = ['project__name', 'title', 'description']
    list_editable = ['order', 'is_featured']
    ordering = ['project', 'order', '-created_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('project', 'media_type', 'file', 'title', 'description')
        }),
        ('Настройки отображения', {
            'fields': ('is_featured', 'order')
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at']
    
    def save_model(self, request, obj, form, change):
        if not change:  # Только при создании
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(ProjectProgress)
class ProjectProgressAdmin(admin.ModelAdmin):
    list_display = ['smr_project', 'completion_percentage', 'current_stage', 'get_progress_status', 'last_updated', 'created_at']
    list_filter = ['completion_percentage', 'last_updated', 'created_at']
    search_fields = ['smr_project__name', 'current_stage', 'description']
    ordering = ['-last_updated']
    readonly_fields = ['last_updated', 'created_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('smr_project', 'completion_percentage', 'current_stage', 'description')
        }),
        ('Медиа', {
            'fields': ('progress_images', 'progress_video_url'),
            'classes': ('collapse',)
        }),
        ('Системная информация', {
            'fields': ('last_updated', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_progress_status(self, obj):
        """Отображение статуса прогресса с цветом"""
        status = obj.get_progress_status()
        color = obj.get_progress_color()
        return format_html(
            '<span class="badge bg-{}">{}</span>',
            color, status
        )
    get_progress_status.short_description = 'Статус прогресса'
