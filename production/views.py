from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.http import JsonResponse
from django.db.models import Q, Sum, Count, F, Avg
from django.core.paginator import Paginator
from .models import *
from .forms import *
from participants.models import Organization
from supply.models import TMC, Warehouse
from pto.models import ProjectP

# Импорт утилит для логирования
try:
    from supply.notifications.utils import log_project_activity, log_work_order_activity, log_material_activity
except ImportError:
    log_project_activity = None
    log_work_order_activity = None
    log_material_activity = None

"""Дашборд модуля Production"""
@login_required
def smr_dashboard(request):
    total_smr = СМР.objects.count()
    active_smr = СМР.objects.filter(status='in_progress').count()
    total_work_orders = WorkOrder.objects.count()
    in_progress_orders = WorkOrder.objects.filter(status='in_progress').count()
    completed_orders = WorkOrder.objects.filter(status='completed').count()
    average_progress = WorkOrder.objects.aggregate(avg_progress=Avg('progress'))['avg_progress'] or 0
    total_material_requests = MaterialRequest.objects.count()
    pending_requests = MaterialRequest.objects.filter(status='new').count()
    recent_smr = СМР.objects.order_by('-created_at')[:5]
    recent_work_orders = WorkOrder.objects.order_by('-created_at')[:5]
    recent_material_requests = MaterialRequest.objects.order_by('-requested_at')[:5]
    recent_material_consumption = MaterialConsumption.objects.order_by('-consumed_at')[:5]
    context = {
        'total_smr': total_smr,
        'active_smr': active_smr,
        'total_work_orders': total_work_orders,
        'in_progress_orders': in_progress_orders,
        'completed_orders': completed_orders,
        'average_progress': round(average_progress, 1),
        'total_material_requests': total_material_requests,
        'pending_requests': pending_requests,
        'recent_smr': recent_smr,
        'recent_work_orders': recent_work_orders,
        'recent_material_requests': recent_material_requests,
        'recent_material_consumption': recent_material_consumption,
        'title': 'Производство'
    }
    return render(request, 'production/dashboard.html', context)

"""Список СМР"""
@login_required
def smr_list(request):
    smr_list = СМР.objects.prefetch_related(
        'sections',
        'pto_projects'
    ).all()
    status_filter = request.GET.get('status')
    if status_filter:
        smr_list = smr_list.filter(status=status_filter)
    search = request.GET.get('search')
    if search:
        smr_list = smr_list.filter(
            Q(name__icontains=search) | 
            Q(address__icontains=search) | 
            Q(description__icontains=search)
        )
    paginator = Paginator(smr_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {
        'page_obj': page_obj,
        'title': 'Список СМР'
    }
    return render(request, 'production/smr/list.html', context)

"""Детальная информация о СМР"""
@login_required
def smr_detail(request, pk):
    smr = get_object_or_404(СМР, pk=pk)
    sections = Section.objects.filter(project=smr).prefetch_related(
        'work_types__workorder_set__contractor',
        'work_types__subwork_types',
        'subsections__work_types__workorder_set__contractor',
        'subsections__work_types__subwork_types'
    ).order_by('order', 'name')
    work_orders = WorkOrder.objects.filter(work_type__section__project=smr)
    total_work_orders_count = work_orders.count()
    completed_work_orders = work_orders.filter(status='completed').count()
    in_progress_work_orders = work_orders.filter(status='in_progress').count()
    avg_progress = work_orders.aggregate(avg=Avg('progress'))['avg'] if work_orders.exists() else 0
    total_sections = sections.count()
    total_work_types = sum(section.work_types.count() for section in sections)
    # Проверяем связанные данные в supply
    try:
        from supply.invoices.models import Invoice
        from supply.deliveries.models import Delivery, UPD
        from supply.documents.models import Document
        has_supply_invoices = Invoice.objects.filter(smr=smr).exists()
        has_supply_deliveries = Delivery.objects.filter(smr=smr).exists()
        has_supply_upds = UPD.objects.filter(smr=smr).exists()
        has_supply_documents = Document.objects.filter(smr=smr).exists()
    except ImportError:
        has_supply_invoices = False
        has_supply_deliveries = False
        has_supply_upds = False
        has_supply_documents = False
    
    has_supply_data = has_supply_invoices or has_supply_deliveries or has_supply_upds or has_supply_documents
    
    context = {
        'smr': smr,
        'sections': sections,
        'work_orders': work_orders,
        'total_work_orders_count': total_work_orders_count,
        'completed_work_orders': completed_work_orders,
        'in_progress_work_orders': in_progress_work_orders,
        'avg_progress': round(avg_progress, 1),
        'total_sections': total_sections,
        'total_work_types': total_work_types,
        'has_work_orders': total_work_orders_count > 0,
        'has_supply_data': has_supply_data,
        'title': f'СМР: {smr.name}'
    }
    return render(request, 'production/smr/detail.html', context)

"""Создание нового СМР"""
@login_required
def smr_create(request):
    if request.method == 'POST':
        form = СМРForm(request.POST)
        if form.is_valid():
            smr = form.save(commit=False)
            smr.created_by = request.user
            smr.save()
            
            # Логируем создание СМР
            if log_project_activity:
                log_project_activity(smr, 'created', user=request.user)
            
            messages.success(request, f'СМР "{smr.name}" успешно создан!')
            return redirect('production:smr_detail', pk=smr.pk)
    else:
        form = СМРForm()
    context = {
        'form': form,
        'title': 'Создание нового СМР'
    }
    return render(request, 'production/smr/form.html', context)

"""Редактирование СМР"""
@login_required
def smr_edit(request, pk):
    smr = get_object_or_404(СМР, pk=pk)
    if request.method == 'POST':
        form = СМРForm(request.POST, instance=smr)
        if form.is_valid():
            form.save()
            messages.success(request, f'СМР "{smr.name}" успешно обновлен!')
            return redirect('production:smr_detail', pk=smr.pk)
    else:
        form = СМРForm(instance=smr)
    
    # Проверяем связанные данные для отображения в шаблоне
    has_work_orders = WorkOrder.objects.filter(
        work_type__section__project=smr
    ).exists() or WorkOrder.objects.filter(
        work_type__subsection__section__project=smr
    ).exists()
    
    # Проверяем связанные данные в supply
    try:
        from supply.invoices.models import Invoice
        from supply.deliveries.models import Delivery, UPD
        from supply.documents.models import Document
        has_supply_invoices = Invoice.objects.filter(smr=smr).exists()
        has_supply_deliveries = Delivery.objects.filter(smr=smr).exists()
        has_supply_upds = UPD.objects.filter(smr=smr).exists()
        has_supply_documents = Document.objects.filter(smr=smr).exists()
    except ImportError:
        has_supply_invoices = False
        has_supply_deliveries = False
        has_supply_upds = False
        has_supply_documents = False
    
    has_supply_data = has_supply_invoices or has_supply_deliveries or has_supply_upds or has_supply_documents
    
    context = {
        'form': form,
        'smr': smr,
        'has_work_orders': has_work_orders,
        'has_supply_data': has_supply_data,
        'title': f'Редактирование СМР: {smr.name}'
    }
    return render(request, 'production/smr/form.html', context)

"""Удаление СМР"""
@login_required
def smr_delete(request, pk):
    smr = get_object_or_404(СМР, pk=pk)
    
    if request.method == 'POST':
        # Проверяем, есть ли связанные данные
        # Проверяем наряды через связанные виды работ
        has_work_orders = WorkOrder.objects.filter(
            work_type__section__project=smr
        ).exists() or WorkOrder.objects.filter(
            work_type__subsection__section__project=smr
        ).exists()
        
        has_sections = smr.sections.exists()
        has_pto_projects = smr.pto_projects.exists()
        
        # Проверяем связанные данные в supply
        try:
            from supply.invoices.models import Invoice
            from supply.deliveries.models import Delivery, UPD
            from supply.documents.models import Document
            has_supply_invoices = Invoice.objects.filter(smr=smr).exists()
            has_supply_deliveries = Delivery.objects.filter(smr=smr).exists()
            has_supply_upds = UPD.objects.filter(smr=smr).exists()
            has_supply_documents = Document.objects.filter(smr=smr).exists()
        except ImportError:
            has_supply_invoices = False
            has_supply_deliveries = False
            has_supply_upds = False
            has_supply_documents = False
        
        has_supply_data = has_supply_invoices or has_supply_deliveries or has_supply_upds or has_supply_documents
        
        if has_work_orders or has_sections or has_pto_projects or has_supply_data:
            error_message = f'Невозможно удалить СМР "{smr.name}". Удалите сначала все связанные данные:'
            if has_work_orders:
                error_message += ' наряды,'
            if has_sections:
                error_message += ' разделы,'
            if has_pto_projects:
                error_message += ' проекты-П,'
            if has_supply_invoices:
                error_message += ' счета,'
            if has_supply_deliveries:
                error_message += ' доставки,'
            if has_supply_upds:
                error_message += ' УПД,'
            if has_supply_documents:
                error_message += ' документы,'
            error_message = error_message.rstrip(',') + '.'
            
            messages.error(request, error_message)
            return redirect('production:smr_detail', pk=smr.pk)
        
        smr_name = smr.name
        smr.delete()
        messages.success(request, f'СМР "{smr_name}" успешно удален!')
        return redirect('production:smr_list')
    
    # Показываем страницу подтверждения удаления
    # Проверяем связанные данные для отображения в шаблоне
    has_work_orders = WorkOrder.objects.filter(
        work_type__section__project=smr
    ).exists() or WorkOrder.objects.filter(
        work_type__subsection__section__project=smr
    ).exists()
    
    # Проверяем связанные данные в supply
    try:
        from supply.invoices.models import Invoice
        from supply.deliveries.models import Delivery, UPD
        from supply.documents.models import Document
        has_supply_invoices = Invoice.objects.filter(smr=smr).exists()
        has_supply_deliveries = Delivery.objects.filter(smr=smr).exists()
        has_supply_upds = UPD.objects.filter(smr=smr).exists()
        has_supply_documents = Document.objects.filter(smr=smr).exists()
    except ImportError:
        has_supply_invoices = False
        has_supply_deliveries = False
        has_supply_upds = False
        has_supply_documents = False
    
    context = {
        'smr': smr,
        'has_work_orders': has_work_orders,
        'has_supply_invoices': has_supply_invoices,
        'has_supply_deliveries': has_supply_deliveries,
        'has_supply_upds': has_supply_upds,
        'has_supply_documents': has_supply_documents,
        'title': f'Удаление СМР: {smr.name}'
    }
    return render(request, 'production/smr/confirm_delete.html', context)

# ===================== РАЗДЕЛЫ =====================
"""Создание нового раздела"""
@login_required
def section_create(request):
    initial_data = {}
    
    # Если передан проект в URL, предварительно выбираем его
    project_id = request.GET.get('project')
    if project_id:
        try:
            project = СМР.objects.get(pk=project_id)
            initial_data['project'] = project
        except СМР.DoesNotExist:
            pass
    
    if request.method == 'POST':
        form = SectionForm(request.POST)
        if form.is_valid():
            section = form.save()
            
            # Автоматически создаем аналогичный раздел в проекте-П
            try:
                # Находим связанный проект-П
                project_p = project.pto_projects.first()
                if project_p:
                    # Создаем технический документ как "раздел" в проекте-П
                    from pto.models import TechnicalDocument
                    technical_doc = TechnicalDocument.objects.create(
                        title=f"Раздел: {section.name}",
                        document_type='other',
                        project=project_p,
                        description=f"Техническая документация для раздела СМР: {section.name}\n\nОписание: {section.description or 'Описание не указано'}",
                        status='draft',
                        created_by=request.user
                    )
                    messages.success(request, f'Раздел "{section.name}" успешно создан! Аналогичный раздел создан в проекте-П.')
                else:
                    messages.success(request, f'Раздел "{section.name}" успешно создан! Проект-П не найден.')
            except Exception as e:
                messages.success(request, f'Раздел "{section.name}" успешно создан! Ошибка при создании раздела в проекте-П: {str(e)}')
            
            return redirect('production:smr_detail', pk=section.project.pk)
    else:
        form = SectionForm(initial=initial_data)
    
    context = {
        'form': form,
        'title': 'Создание нового раздела СМР'
    }
    return render(request, 'production/section/form.html', context)

"""Редактирование раздела"""
@login_required
def section_edit(request, pk):
    section = get_object_or_404(
        Section.objects.prefetch_related(
            'work_types__subwork_types',
            'subsections__work_types__subwork_types'
        ), 
        pk=pk
    )
    
    if request.method == 'POST':
        form = SectionForm(request.POST, instance=section)
        if form.is_valid():
            form.save()
            messages.success(request, f'Раздел "{section.name}" успешно обновлен!')
            return redirect('production:section_edit', pk=section.pk)
    else:
        form = SectionForm(instance=section)
    
    # Подсчитываем общее количество подвидов работ
    total_subwork_types = 0
    # Подвиды работ в видах работ раздела
    for work_type in section.work_types.all():
        total_subwork_types += work_type.subwork_types.count()
    # Подвиды работ в подразделах
    for subsection in section.subsections.all():
        for work_type in subsection.work_types.all():
            total_subwork_types += work_type.subwork_types.count()
    
    context = {
        'form': form,
        'section': section,
        'total_subwork_types': total_subwork_types,
        'title': f'Редактирование раздела: {section.name}'
    }
    
    return render(request, 'production/section/detail_edit.html', context)

"""Удаление раздела"""
@login_required
def section_delete(request, pk):
    section = get_object_or_404(Section, pk=pk)
    project = section.project
    
    if request.method == 'POST':
        section_name = section.name
        section.delete()
        messages.success(
            request, 
            f'Раздел "{section_name}" успешно удален!'
        )
        return redirect('production:smr_detail', pk=project.pk)
    
    # Подсчет связанных объектов
    subsections_count = section.subsections.count()
    work_types_count = section.work_types.count()
    total_works = Work.objects.filter(
        Q(work_type__section=section) | 
        Q(work_type__subsection__section=section) |
        Q(work_subtype__work_type__section=section) |
        Q(work_subtype__work_type__subsection__section=section)
    ).count()
    total_materials = WorkMaterial.objects.filter(
        Q(work_type__section=section) | 
        Q(work_type__subsection__section=section) |
        Q(work_subtype__work_type__section=section) |
        Q(work_subtype__work_type__subsection__section=section)
    ).count()
    
    context = {
        'object': section,
        'object_type': 'раздел',
        'project': project,
        'subsections_count': subsections_count,
        'work_types_count': work_types_count,
        'total_works': total_works,
        'total_materials': total_materials,
        'title': f'Удаление раздела: {section.name}'
    }
    return render(request, 'production/confirm_delete.html', context)

# ===================== ПОДРАЗДЕЛЫ =====================

"""Создание нового подраздела"""
@login_required
def subsection_create(request):
    initial_data = {}
    
    # Если передан раздел в URL, предварительно выбираем его
    section_id = request.GET.get('section')
    project_id = request.GET.get('project')
    
    if section_id:
        try:
            section = Section.objects.get(pk=section_id)
            initial_data['section'] = section
        except Section.DoesNotExist:
            pass
    elif project_id:
        # Если передан только проект, пользователь может выбрать любой раздел этого проекта
        try:
            project = СМР.objects.get(pk=project_id)
            # Не устанавливаем раздел по умолчанию, но форма будет фильтровать по проекту
            initial_data['_project'] = project  # Специальное поле для передачи в форму
        except СМР.DoesNotExist:
            pass
    
    if request.method == 'POST':
        form = SubsectionForm(request.POST)
        if form.is_valid():
            subsection = form.save()
            messages.success(
                request, 
                f'Подраздел "{subsection.name}" успешно создан! '
                f'Вы можете создать ещё подразделы в разделе "{subsection.section.name}" при необходимости.'
            )
            return redirect('production:smr_detail', pk=subsection.section.project.pk)
    else:
        form = SubsectionForm(initial=initial_data)
        
        # Если нужно фильтровать по проекту без выбора конкретного раздела
        if project_id and not section_id:
            try:
                project = СМР.objects.get(pk=project_id)
                form.fields['section'].queryset = Section.objects.filter(project=project)
            except СМР.DoesNotExist:
                pass
    
    context = {
        'form': form,
        'title': 'Создание нового подраздела'
    }
    return render(request, 'production/subsection/form.html', context)

"""Редактирование подраздела"""
@login_required
def subsection_edit(request, pk):
    subsection = get_object_or_404(
        Subsection.objects.prefetch_related('work_types__subwork_types').select_related('section__project'), 
        pk=pk
    )
    
    if request.method == 'POST':
        form = SubsectionForm(request.POST, instance=subsection)
        if form.is_valid():
            form.save()
            messages.success(request, f'Подраздел "{subsection.name}" успешно обновлен!')
            return redirect('production:subsection_edit', pk=subsection.pk)  # Остаемся на странице редактирования
    else:
        form = SubsectionForm(instance=subsection)
    
    # Подсчитываем количество подвидов работ
    total_subwork_types = sum(wt.subwork_types.count() for wt in subsection.work_types.all())
    
    context = {
        'form': form,
        'subsection': subsection,
        'total_subwork_types': total_subwork_types,
        'title': f'Редактирование подраздела: {subsection.name}'
    }
    return render(request, 'production/subsection/detail_edit.html', context)


"""Удаление подраздела"""
@login_required
def subsection_delete(request, pk):
    subsection = get_object_or_404(Subsection, pk=pk)
    project = subsection.section.project
    
    if request.method == 'POST':
        subsection_name = subsection.name
        subsection.delete()
        messages.success(
            request, 
            f'Подраздел "{subsection_name}" успешно удален!'
        )
        return redirect('production:smr_detail', pk=project.pk)
    
    # Подсчет связанных объектов
    work_types_count = subsection.work_types.count()
    total_works = Work.objects.filter(
        Q(work_type__subsection=subsection) |
        Q(work_subtype__work_type__subsection=subsection)
    ).count()
    total_materials = WorkMaterial.objects.filter(
        Q(work_type__subsection=subsection) |
        Q(work_subtype__work_type__subsection=subsection)
    ).count()
    
    context = {
        'object': subsection,
        'object_type': 'подраздел',
        'project': project,
        'work_types_count': work_types_count,
        'total_works': total_works,
        'total_materials': total_materials,
        'title': f'Удаление подраздела: {subsection.name}'
    }
    return render(request, 'production/confirm_delete.html', context)

# ===================== ВИДЫ РАБОТ =====================
"""Создание нового вида работ"""
@login_required
def work_type_create(request):
    initial_data = {}
    creation_context = {}  # Контекст создания для правильной логики
    
    # Если передан раздел в URL, предварительно выбираем его
    section_id = request.GET.get('section')
    if section_id:
        try:
            section = Section.objects.get(pk=section_id)
            initial_data['section'] = section
            creation_context['section'] = section
        except Section.DoesNotExist:
            pass
    
    # Если передан подраздел в URL, предварительно выбираем его
    subsection_id = request.GET.get('subsection')
    if subsection_id:
        try:
            subsection = Subsection.objects.get(pk=subsection_id)
            initial_data['subsection'] = subsection
            # Также добавляем раздел подраздела
            initial_data['section'] = subsection.section
            creation_context['subsection'] = subsection
            creation_context['section'] = subsection.section
        except Subsection.DoesNotExist:
            pass
    
    # Если передан проект в URL, фильтруем разделы
    project_id = request.GET.get('project')
    if project_id:
        try:
            project = СМР.objects.get(pk=project_id)
            # Если не выбран раздел, выбираем первый доступный
            if not section_id and not subsection_id:
                first_section = project.sections.first()
                if first_section:
                    initial_data['section'] = first_section
                    creation_context['section'] = first_section
        except СМР.DoesNotExist:
            pass
    
    if request.method == 'POST':
        form = WorkTypeForm(request.POST, creation_context=creation_context)
        if form.is_valid():
            work_type = form.save(commit=False)
            
            # Логика правильной привязки:
            # Если есть подраздел в контексте - привязываем к подразделу
            if 'subsection' in creation_context:
                work_type.subsection = creation_context['subsection']
                work_type.section = None  # Убираем связь с разделом напрямую
            # Если есть только раздел - проверяем, есть ли в нем подразделы
            elif 'section' in creation_context:
                section = creation_context['section']
                if section.subsections.exists():
                    # Если в разделе есть подразделы, показываем ошибку
                    messages.error(request, 
                        f'В разделе "{section.name}" есть подразделы. '
                        'Виды работ должны добавляться к конкретному подразделу, а не напрямую к разделу.')
                    form.add_error(None, 
                        'Выберите подраздел или создайте вид работ из контекста подраздела.')
                else:
                    # Если в разделе нет подразделов - привязываем к разделу
                    work_type.section = section
                    work_type.subsection = None
            
            if not form.errors:
                work_type.save()
                messages.success(request, f'Вид работ "{work_type.name}" успешно создан!')
                
                # Определяем проект для редиректа
                project = work_type.get_project()
                if project:
                    project_pk = project.pk
                else:
                    # Fallback - ищем любой связанный проект
                    project_pk = СМР.objects.first().pk
                    
                return redirect('production:smr_detail', pk=project_pk)
    else:
        form = WorkTypeForm(initial=initial_data, creation_context=creation_context)
    
    context = {
        'form': form,
        'creation_context': creation_context,
        'title': 'Создание нового вида работ'
    }
    return render(request, 'production/work/type_form.html', context)

"""Редактирование вида работ"""
@login_required
def work_type_edit(request, pk):
    work_type = get_object_or_404(WorkType, pk=pk)
    
    if request.method == 'POST':
        form = WorkTypeForm(request.POST, instance=work_type)
        if form.is_valid():
            form.save()
            messages.success(request, f'Вид работ "{work_type.name}" успешно обновлен!')
            
            # Определяем проект для редиректа
            project = work_type.get_project()
            if project:
                project_pk = project.pk
            else:
                # Fallback - ищем любой связанный проект
                project_pk = СМР.objects.first().pk
                
            return redirect('production:smr_detail', pk=project_pk)
    else:
        form = WorkTypeForm(instance=work_type)
    
    context = {
        'form': form,
        'work_type': work_type,
        'title': f'Редактирование вида работ: {work_type.name}'
    }
    return render(request, 'production/work/type_form.html', context)

"""Удаление вида работ"""
@login_required
def work_type_delete(request, pk):
    work_type = get_object_or_404(WorkType, pk=pk)
    
    # Определяем проект
    if work_type.section:
        project = work_type.section.project
    elif work_type.subsection:
        project = work_type.subsection.section.project
    else:
        project = СМР.objects.first()  # Fallback
    
    if request.method == 'POST':
        work_type_name = work_type.name
        work_type.delete()
        messages.success(
            request, 
            f'Вид работ "{work_type_name}" успешно удален!'
        )
        return redirect('production:smr_detail', pk=project.pk)
    
    # Подсчет связанных объектов
    work_subtypes_count = work_type.subwork_types.count()
    direct_works = Work.objects.filter(work_type=work_type).count()
    subtype_works = Work.objects.filter(work_subtype__work_type=work_type).count()
    direct_materials = WorkMaterial.objects.filter(work_type=work_type).count()
    subtype_materials = WorkMaterial.objects.filter(work_subtype__work_type=work_type).count()
    
    context = {
        'object': work_type,
        'object_type': 'вид работ',
        'project': project,
        'work_subtypes_count': work_subtypes_count,
        'direct_works': direct_works,
        'subtype_works': subtype_works,
        'total_works': direct_works + subtype_works,
        'direct_materials': direct_materials,
        'subtype_materials': subtype_materials,
        'total_materials': direct_materials + subtype_materials,
        'title': f'Удаление вида работ: {work_type.name}'
    }
    return render(request, 'production/confirm_delete.html', context)

# ===================== ПОДВИДЫ РАБОТ =====================
"""Создание нового подвида работ"""
@login_required
def work_subtype_create(request):
    initial_data = {}
    
    # Если передан вид работ в URL, предварительно выбираем его
    work_type_id = request.GET.get('work_type')
    if work_type_id:
        try:
            work_type = WorkType.objects.get(pk=work_type_id)
            initial_data['work_type'] = work_type
        except WorkType.DoesNotExist:
            pass
    
    if request.method == 'POST':
        form = WorkSubtypeForm(request.POST)
        if form.is_valid():
            work_subtype = form.save()
            messages.success(
                request, 
                f'Подвид работ "{work_subtype.name}" успешно создан! '
                f'Вы можете создать ещё подвиды для вида работ "{work_subtype.work_type.name}" при необходимости.'
            )
            
            # Определяем проект для редиректа
            if work_subtype.work_type.section:
                project_pk = work_subtype.work_type.section.project.pk
            elif work_subtype.work_type.subsection:
                project_pk = work_subtype.work_type.subsection.section.project.pk
            else:
                # Fallback - ищем любой связанный проект
                project_pk = СМР.objects.first().pk
                
            return redirect('production:smr_detail', pk=project_pk)
    else:
        form = WorkSubtypeForm(initial=initial_data)
    
    context = {
        'form': form,
        'title': 'Создание нового подвида работ'
    }
    return render(request, 'production/work/subtype_form.html', context)

"""Редактирование подвида работ"""
@login_required
def work_subtype_edit(request, pk):
    work_subtype = get_object_or_404(WorkSubtype, pk=pk)
    
    if request.method == 'POST':
        form = WorkSubtypeForm(request.POST, instance=work_subtype)
        if form.is_valid():
            form.save()
            messages.success(
                request, 
                f'Подвид работ "{work_subtype.name}" успешно обновлен! '
                f'Вы можете создать дополнительные подвиды для этого вида работ при необходимости.'
            )
            
            # Определяем проект для редиректа
            if work_subtype.work_type.section:
                project_pk = work_subtype.work_type.section.project.pk
            elif work_subtype.work_type.subsection:
                project_pk = work_subtype.work_type.subsection.section.project.pk
            else:
                # Fallback - ищем любой связанный проект
                project_pk = СМР.objects.first().pk
                
            return redirect('production:smr_detail', pk=project_pk)
    else:
        form = WorkSubtypeForm(instance=work_subtype)
    
    context = {
        'form': form,
        'work_subtype': work_subtype,
        'title': f'Редактирование подвида работ: {work_subtype.name}'
    }
    return render(request, 'production/work/subtype_form.html', context)

"""Удаление подвида работ"""
@login_required
def work_subtype_delete(request, pk):
    work_subtype = get_object_or_404(WorkSubtype, pk=pk)
    
    # Определяем проект
    if work_subtype.work_type.section:
        project = work_subtype.work_type.section.project
    elif work_subtype.work_type.subsection:
        project = work_subtype.work_type.subsection.section.project
    else:
        project = СМР.objects.first()  # Fallback
    
    if request.method == 'POST':
        work_subtype_name = work_subtype.name
        work_subtype.delete()
        messages.success(
            request, 
            f'Подвид работ "{work_subtype_name}" успешно удален!'
        )
        return redirect('production:smr_detail', pk=project.pk)
    
    # Подсчет связанных объектов
    works_count = Work.objects.filter(work_subtype=work_subtype).count()
    materials_count = WorkMaterial.objects.filter(work_subtype=work_subtype).count()
    
    context = {
        'object': work_subtype,
        'object_type': 'подвид работ',
        'project': project,
        'total_works': works_count,
        'total_materials': materials_count,
        'title': f'Удаление подвида работ: {work_subtype.name}'
    }
    return render(request, 'production/confirm_delete.html', context)


# ===================== НАРЯДЫ НА РАБОТУ =====================
"""Список нарядов на работу"""
@login_required
def work_order_list(request):
    work_orders = WorkOrder.objects.all()
    
    # Фильтрация
    status_filter = request.GET.get('status')
    if status_filter:
        work_orders = work_orders.filter(status=status_filter)
    
    project_filter = request.GET.get('project')
    if project_filter:
        work_orders = work_orders.filter(work_type__section__project_id=project_filter)
    
    # Поиск
    search = request.GET.get('search')
    if search:
        work_orders = work_orders.filter(
            Q(title__icontains=search) | 
            Q(description__icontains=search) |
            Q(work_type__section__project__name__icontains=search) |
            Q(contractor__name__icontains=search)
        )
    
    paginator = Paginator(work_orders, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Получаем список СМР для фильтра
    projects = СМР.objects.all()
    
    context = {
        'page_obj': page_obj,
        'projects': projects,
        'title': 'Список нарядов на работу'
    }
    return render(request, 'production/work/order_list.html', context)

"""Детальная информация о наряде на работу"""
@login_required
def work_order_detail(request, pk):
    work_order = get_object_or_404(WorkOrder, pk=pk)
    material_requests = work_order.materialrequest_set.all()
    material_consumption = MaterialConsumption.objects.filter(work_type=work_order.work_type)
    work_progress = work_order.workprogress_set.all()
    
    context = {
        'work_order': work_order,
        'material_requests': material_requests,
        'material_consumption': material_consumption,
        'work_progress': work_progress,
        'title': f'Наряд на работу: {work_order.title}'
    }
    return render(request, 'production/work/order_detail.html', context)


"""Создание нового наряда на работу"""
@login_required
def work_order_create(request):
    initial_data = {}
    
    # Если передан вид работ в URL, предварительно выбираем его
    work_type_id = request.GET.get('work_type')
    if work_type_id:
        try:
            work_type = WorkType.objects.get(pk=work_type_id)
            initial_data['work_type'] = work_type
        except WorkType.DoesNotExist:
            pass
    
    # Если передан подвид работ в URL, предварительно выбираем его
    work_subtype_id = request.GET.get('work_subtype')
    if work_subtype_id:
        try:
            work_subtype = WorkSubtype.objects.get(pk=work_subtype_id)
            initial_data['work_subtype'] = work_subtype
            # Автоматически выбираем вид работ для этого подвида
            initial_data['work_type'] = work_subtype.work_type
        except WorkSubtype.DoesNotExist:
            pass
    
    # Если передан проект в URL, фильтруем виды работ
    project_id = request.GET.get('project')
    if project_id:
        try:
            project = СМР.objects.get(pk=project_id)
            # Если не выбран вид работ, выбираем первый доступный
            if not work_type_id and not work_subtype_id:
                first_work_type = WorkType.objects.filter(section__project=project).first()
                if first_work_type:
                    initial_data['work_type'] = first_work_type
        except СМР.DoesNotExist:
            pass
    
    if request.method == 'POST':
        form = WorkOrderForm(request.POST)
        if form.is_valid():
            work_order = form.save(commit=False)
            work_order.created_by = request.user
            work_order.save()
            # Логируем создание наряда
            if log_work_order_activity:
                log_work_order_activity(work_order, 'created', user=request.user)
            
            messages.success(request, f'Наряд "{work_order.title}" успешно создан!')
            return redirect('production:work_order_detail', pk=work_order.pk)
    else:
        form = WorkOrderForm(initial=initial_data)
    context = {
        'form': form,
        'title': 'Создание нового наряда'
    }
    return render(request, 'production/work/order_form.html', context)

"""Создание наряда для конкретного вида работ"""
@login_required
def work_order_create_from_work_type(request, work_type_id):
    work_type = get_object_or_404(WorkType, pk=work_type_id)
    initial_data = {'work_type': work_type}
    
    if request.method == 'POST':
        form = WorkOrderForm(request.POST, initial=initial_data)
        if form.is_valid():
            work_order = form.save(commit=False)
            work_order.created_by = request.user
            work_order.save()
            # Логируем создание наряда
            if log_work_order_activity:
                log_work_order_activity(work_order, 'created', user=request.user)
            
            messages.success(request, f'Наряд "{work_order.title}" для вида работ "{work_type.name}" успешно создан!')
            return redirect('production:work_order_detail', pk=work_order.pk)
    else:
        form = WorkOrderForm(initial=initial_data)
    
    context = {
        'form': form,
        'work_type': work_type,
        'title': f'Создание наряда для вида работ: {work_type.name}'
    }
    return render(request, 'production/work/order_form.html', context)

"""Создание наряда для конкретного подвида работ"""
@login_required
def work_order_create_from_work_subtype(request, work_subtype_id):
    work_subtype = get_object_or_404(WorkSubtype, pk=work_subtype_id)
    initial_data = {'work_subtype': work_subtype, 'work_type': work_subtype.work_type}
    
    if request.method == 'POST':
        form = WorkOrderForm(request.POST, initial=initial_data)
        if form.is_valid():
            work_order = form.save(commit=False)
            work_order.created_by = request.user
            work_order.save()
            # Логируем создание наряда
            if log_work_order_activity:
                log_work_order_activity(work_order, 'created', user=request.user)
            
            messages.success(request, f'Наряд "{work_order.title}" для подвида работ "{work_subtype.name}" успешно создан!')
            return redirect('production:work_order_detail', pk=work_order.pk)
    else:
        form = WorkOrderForm(initial=initial_data)
    
    context = {
        'form': form,
        'work_subtype': work_subtype,
        'work_type': work_subtype.work_type,
        'title': f'Создание наряда для подвида работ: {work_subtype.name}'
    }
    return render(request, 'production/work/order_form.html', context)

"""API для получения подвидов работ по виду работ"""
def get_work_type_subtypes(request, work_type_id):
    try:
        work_type = WorkType.objects.get(pk=work_type_id)
        subtypes = WorkSubtype.objects.filter(work_type=work_type).values('id', 'name')
        return JsonResponse({'subtypes': list(subtypes)})
    except WorkType.DoesNotExist:
        return JsonResponse({'subtypes': []}, status=404)

"""Создание заявки на материалы из наряда"""
@login_required
def create_material_request_from_work_order(request, work_order_id):
    work_order = get_object_or_404(WorkOrder, pk=work_order_id)
    
    if request.method == 'POST':
        form = MaterialRequestFromWorkOrderForm(request.POST)
        if form.is_valid():
            material_request = form.save(commit=False)
            material_request.work_order = work_order
            material_request.requested_by = request.user
            material_request.title = f'Заявка на материалы для наряда: {work_order.title}'
            material_request.save()
            
            messages.success(request, f'Заявка на материалы "{material_request.material.name}" успешно создана!')
            return redirect('production:work_order_detail', pk=work_order.pk)
    else:
        form = MaterialRequestFromWorkOrderForm()
    
    context = {
        'form': form,
        'work_order': work_order,
        'title': f'Создание заявки на материалы для наряда: {work_order.title}'
    }
    return render(request, 'production/material/request_form_from_work_order.html', context)

"""Редактирование наряда на работу"""
@login_required
def work_order_edit(request, pk):
    work_order = get_object_or_404(WorkOrder, pk=pk)
    if request.method == 'POST':
        form = WorkOrderForm(request.POST, instance=work_order)
        if form.is_valid():
            form.save()
            messages.success(request, f'Наряд "{work_order.title}" успешно обновлен!')
            return redirect('production:work_order_detail', pk=work_order.pk)
    else:
        form = WorkOrderForm(instance=work_order)
    context = {
        'form': form,
        'work_order': work_order,
        'title': f'Редактирование наряда: {work_order.title}'
    }
    return render(request, 'production/work/order_form.html', context)

"""Удаление наряда на работу"""
@login_required
def work_order_delete(request, pk):
    work_order = get_object_or_404(WorkOrder, pk=pk)
    work_order.delete()
    messages.success(request, f'Наряд "{work_order.title}" успешно удален!')
    return redirect('production:work_order_list')   

# ===================== ЗАЯВКИ НА МАТЕРИАЛЫ =====================
"""Список заявок на материалы"""
@login_required
def material_request_list(request):
    material_requests = MaterialRequest.objects.all()
    
    # Фильтрация
    status_filter = request.GET.get('status')
    if status_filter:
        material_requests = material_requests.filter(status=status_filter)
    
    # Поиск
    search = request.GET.get('search')
    if search:
        material_requests = material_requests.filter(
            Q(material__name__icontains=search) |
            Q(work_order__title__icontains=search) |
            Q(warehouse__name__icontains=search)
        )
    
    paginator = Paginator(material_requests, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Список заявок на материалы'
    }
    return render(request, 'production/material/request_list.html', context)

"""Детальная информация о заявке на материалы"""
@login_required
def material_request_detail(request, pk):
    material_request = get_object_or_404(MaterialRequest, pk=pk)
    
    context = {
        'material_request': material_request,
        'title': f'Заявка на {material_request.material.name}'
    }
    return render(request, 'production/material/request_detail.html', context)

"""Создание новой заявки на материалы"""
@login_required
def material_request_create(request):
    if request.method == 'POST':
        form = MaterialRequestForm(request.POST)
        if form.is_valid():
            material_request = form.save(commit=False)
            material_request.requested_by = request.user
            material_request.save()
            messages.success(request, f'Заявка на {material_request.material.name} успешно создана!')
            return redirect('production:material_request_list')
    else:
        form = MaterialRequestForm()
    
    context = {
        'form': form,
        'title': 'Создание заявки на материалы'
    }
    return render(request, 'production/material/request_form.html', context)

"""Редактирование заявки на материалы"""
@login_required
def material_request_edit(request, pk):
    material_request = get_object_or_404(MaterialRequest, pk=pk)
    
    if request.method == 'POST':
        form = MaterialRequestForm(request.POST, instance=material_request)
        if form.is_valid():
            form.save()
            messages.success(request, f'Заявка на {material_request.material.name} успешно обновлена!')
            return redirect('production:material_request_list')
    else:
        form = MaterialRequestForm(instance=material_request)
    
    context = {
        'form': form,
        'material_request': material_request,
        'title': f'Редактирование заявки на {material_request.material.name}'
    }
    return render(request, 'production/material/request_form.html', context)

# ===================== РАСХОДЫ МАТЕРИАЛОВ =====================
"""Список расходов материалов"""
@login_required
def material_consumption_list(request):
    material_consumption = MaterialConsumption.objects.all()
    
    # Поиск
    search = request.GET.get('search')
    if search:
        material_consumption = material_consumption.filter(
            Q(material__name__icontains=search) |
            Q(work_type__name__icontains=search) |
            Q(work_type__section__project__name__icontains=search)
        )
    
    paginator = Paginator(material_consumption, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Список расходов материалов'
    }
    return render(request, 'production/material/consumption_list.html', context)

"""Создание нового расхода материалов"""
@login_required
def material_consumption_create(request):
    if request.method == 'POST':
        form = MaterialConsumptionForm(request.POST)
        if form.is_valid():
            material_consumption = form.save(commit=False)
            material_consumption.consumed_by = request.user
            material_consumption.save()
            messages.success(request, f'Расход {material_consumption.material.name} успешно зафиксирован!')
            return redirect('production:material_consumption_list')
    else:
        form = MaterialConsumptionForm()
    
    context = {
        'form': form,
        'title': 'Создание расхода материалов'
    }
    return render(request, 'production/material/consumption_form.html', context)

"""Редактирование расхода материалов"""
@login_required
def material_consumption_edit(request, pk):
    material_consumption = get_object_or_404(MaterialConsumption, pk=pk)
    
    if request.method == 'POST':
        form = MaterialConsumptionForm(request.POST, instance=material_consumption)
        if form.is_valid():
            form.save()
            messages.success(request, f'Расход {material_consumption.material.name} успешно обновлен!')
            return redirect('production:material_consumption_list')
    else:
        form = MaterialConsumptionForm(instance=material_consumption)
    
    context = {
        'form': form,
        'material_consumption': material_consumption,
        'title': f'Редактирование расхода {material_consumption.material.name}'
    }
    return render(request, 'production/material/consumption_form.html', context)


"""Список прогресса работ"""
@login_required
def work_progress_list(request):
    work_progress = WorkProgress.objects.all()
    
    # Фильтрация по проекту
    project_filter = request.GET.get('project')
    if project_filter:
        work_progress = work_progress.filter(work_order__work_type__section__project_id=project_filter)
    
    paginator = Paginator(work_progress, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Список прогресса работ'
    }
    return render(request, 'production/work/progress_list.html', context)


# ===== EXCEL ЭКСПОРТ/ИМПОРТ =====

from django.http import HttpResponse
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from decimal import Decimal
import io

"""Экспорт структуры проекта СМР в Excel"""
@login_required
def export_project_to_excel(request, pk):
    smr = get_object_or_404(СМР, pk=pk)
    
    # Создаем новую рабочую книгу
    wb = Workbook()
    
    # Удаляем стандартный лист
    wb.remove(wb.active)
    
    # Создаем листы
    ws_info = wb.create_sheet("Информация о проекте")
    ws_structure = wb.create_sheet("Структура проекта")
    ws_works = wb.create_sheet("Работы")
    ws_materials = wb.create_sheet("Материалы")
    ws_template = wb.create_sheet("Шаблон для импорта")
    
    # Стили
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    subheader_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # === ЛИСТ: Информация о проекте ===
    ws_info['A1'] = "ИНФОРМАЦИЯ О ПРОЕКТЕ СМР"
    ws_info['A1'].font = Font(bold=True, size=16)
    ws_info['A1'].fill = header_fill
    ws_info['A1'].font = Font(bold=True, size=16, color="FFFFFF")
    
    info_data = [
        ["Название проекта", smr.name],
        ["Описание", smr.description or ""],
        ["Адрес объекта", smr.address or ""],
        ["Дата начала", smr.start_date.strftime("%d.%m.%Y") if smr.start_date else ""],
        ["Дата окончания", smr.end_date.strftime("%d.%m.%Y") if smr.end_date else ""],
        ["Прораб", str(smr.manager) if smr.manager else ""],
        ["Статус", smr.get_status_display()],
        ["Дата создания", smr.created_at.strftime("%d.%m.%Y") if smr.created_at else ""],
        ["Плановая стоимость", f"{smr.planned_cost:,.2f} руб." if smr.planned_cost else "Не указана"],
        ["Фактическая стоимость", f"{smr.actual_cost:,.2f} руб." if smr.actual_cost else "Не указана"],
        ["Общая стоимость (себестоимость)", f"{smr.get_total_cost('cost_price'):,.2f} руб."],
        ["Общая стоимость (клиентская)", f"{smr.get_total_cost('client_price'):,.2f} руб."],
    ]
    
    for row, (label, value) in enumerate(info_data, start=3):
        ws_info[f'A{row}'] = label
        ws_info[f'B{row}'] = value
        ws_info[f'A{row}'].font = Font(bold=True)
        ws_info[f'A{row}'].fill = subheader_fill
    
    # === ЛИСТ: Структура проекта ===
    ws_structure['A1'] = "СТРУКТУРА ПРОЕКТА"
    ws_structure['A1'].font = Font(bold=True, size=14, color="FFFFFF")
    ws_structure['A1'].fill = header_fill
    
    structure_headers = [
        "Уровень", "Тип", "Название", "Описание", "Единица", 
        "Количество", "Себестоимость (руб.)", "Клиентская цена (руб.)"
    ]
    
    for col, header in enumerate(structure_headers, start=1):
        cell = ws_structure.cell(row=2, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = border
    
    row = 3
    
    # Добавляем структуру проекта
    for section in smr.sections.all():
        ws_structure.cell(row=row, column=1, value="1")  # Уровень
        ws_structure.cell(row=row, column=2, value="Раздел")
        ws_structure.cell(row=row, column=3, value=section.name)
        ws_structure.cell(row=row, column=4, value=section.description or "")
        ws_structure.cell(row=row, column=7, value=float(section.get_total_cost('cost_price')))
        ws_structure.cell(row=row, column=8, value=float(section.get_total_cost('client_price')))
        row += 1
        
        # Подразделы
        for subsection in section.subsections.all():
            ws_structure.cell(row=row, column=1, value="2")
            ws_structure.cell(row=row, column=2, value="Подраздел")
            ws_structure.cell(row=row, column=3, value=subsection.name)
            ws_structure.cell(row=row, column=4, value=subsection.description or "")
            ws_structure.cell(row=row, column=7, value=float(subsection.get_total_cost('cost_price')))
            ws_structure.cell(row=row, column=8, value=float(subsection.get_total_cost('client_price')))
            row += 1
            
            # Виды работ подраздела
            for work_type in subsection.work_types.all():
                ws_structure.cell(row=row, column=1, value="3")
                ws_structure.cell(row=row, column=2, value="Вид работ")
                ws_structure.cell(row=row, column=3, value=work_type.name)
                ws_structure.cell(row=row, column=4, value=work_type.description or "")
                ws_structure.cell(row=row, column=5, value=work_type.unit)
                ws_structure.cell(row=row, column=7, value=float(work_type.get_total_cost('cost_price')))
                ws_structure.cell(row=row, column=8, value=float(work_type.get_total_cost('client_price')))
                row += 1
                
                # Подвиды работ
                for subtype in work_type.subwork_types.all():
                    ws_structure.cell(row=row, column=1, value="4")
                    ws_structure.cell(row=row, column=2, value="Подвид работ")
                    ws_structure.cell(row=row, column=3, value=subtype.name)
                    ws_structure.cell(row=row, column=4, value=subtype.description or "")
                    ws_structure.cell(row=row, column=5, value=subtype.unit)
                    ws_structure.cell(row=row, column=7, value=float(subtype.get_total_cost('cost_price')))
                    ws_structure.cell(row=row, column=8, value=float(subtype.get_total_cost('client_price')))
                    row += 1
        
        # Виды работ раздела (без подразделов)
        for work_type in section.work_types.all():
            ws_structure.cell(row=row, column=1, value="2")
            ws_structure.cell(row=row, column=2, value="Вид работ")
            ws_structure.cell(row=row, column=3, value=work_type.name)
            ws_structure.cell(row=row, column=4, value=work_type.description or "")
            ws_structure.cell(row=row, column=5, value=work_type.unit)
            ws_structure.cell(row=row, column=7, value=float(work_type.get_total_cost('cost_price')))
            ws_structure.cell(row=row, column=8, value=float(work_type.get_total_cost('client_price')))
            row += 1
            
            # Подвиды работ
            for subtype in work_type.subwork_types.all():
                ws_structure.cell(row=row, column=1, value="3")
                ws_structure.cell(row=row, column=2, value="Подвид работ")
                ws_structure.cell(row=row, column=3, value=subtype.name)
                ws_structure.cell(row=row, column=4, value=subtype.description or "")
                ws_structure.cell(row=row, column=5, value=subtype.unit)
                ws_structure.cell(row=row, column=7, value=float(subtype.get_total_cost('cost_price')))
                ws_structure.cell(row=row, column=8, value=float(subtype.get_total_cost('client_price')))
                row += 1
    
    # === ЛИСТ: Работы ===
    ws_works['A1'] = "РАБОТЫ ПРОЕКТА"
    ws_works['A1'].font = Font(bold=True, size=14, color="FFFFFF")
    ws_works['A1'].fill = header_fill
    
    works_headers = [
        "Название работы", "Вид работ", "Подвид работ", "Количество", "Единица",
        "Себестоимость", "Факт", "Расчётная", "Клиентская",
        "Себестоимость с НДС", "Факт с НДС", "Расчётная с НДС", "Клиентская с НДС"
    ]
    
    for col, header in enumerate(works_headers, start=1):
        cell = ws_works.cell(row=2, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = border
    
    row = 3
    for work in Work.objects.filter(
        Q(work_type__section__project=smr) | 
        Q(work_type__subsection__section__project=smr) |
        Q(work_subtype__work_type__section__project=smr) |
        Q(work_subtype__work_type__subsection__section__project=smr)
    ):
        ws_works.cell(row=row, column=1, value=work.name)
        ws_works.cell(row=row, column=2, value=str(work.work_type) if work.work_type else "")
        ws_works.cell(row=row, column=3, value=str(work.work_subtype) if work.work_subtype else "")
        ws_works.cell(row=row, column=4, value=float(work.quantity))
        ws_works.cell(row=row, column=5, value=work.unit)
        ws_works.cell(row=row, column=6, value=float(work.cost_price_without_vat))
        ws_works.cell(row=row, column=7, value=float(work.actual_price_without_vat))
        ws_works.cell(row=row, column=8, value=float(work.calculated_price_without_vat))
        ws_works.cell(row=row, column=9, value=float(work.client_price_without_vat))
        ws_works.cell(row=row, column=10, value=float(work.cost_price_with_vat))
        ws_works.cell(row=row, column=11, value=float(work.actual_price_with_vat))
        ws_works.cell(row=row, column=12, value=float(work.calculated_price_with_vat))
        ws_works.cell(row=row, column=13, value=float(work.client_price_with_vat))
        row += 1
    
    # === ЛИСТ: Материалы ===
    ws_materials['A1'] = "МАТЕРИАЛЫ ПРОЕКТА"
    ws_materials['A1'].font = Font(bold=True, size=14, color="FFFFFF")
    ws_materials['A1'].fill = header_fill
    
    materials_headers = [
        "Название материала", "Вид работ", "Подвид работ", "Количество", "Единица",
        "Себестоимость", "Факт", "Расчётная", "Клиентская",
        "Себестоимость с НДС", "Факт с НДС", "Расчётная с НДС", "Клиентская с НДС"
    ]
    
    for col, header in enumerate(materials_headers, start=1):
        cell = ws_materials.cell(row=2, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = border
    
    row = 3
    for material in WorkMaterial.objects.filter(
        Q(work_type__section__project=smr) | 
        Q(work_type__subsection__section__project=smr) |
        Q(work_subtype__work_type__section__project=smr) |
        Q(work_subtype__work_type__subsection__section__project=smr)
    ):
        ws_materials.cell(row=row, column=1, value=material.name)
        ws_materials.cell(row=row, column=2, value=str(material.work_type) if material.work_type else "")
        ws_materials.cell(row=row, column=3, value=str(material.work_subtype) if material.work_subtype else "")
        ws_materials.cell(row=row, column=4, value=float(material.quantity))
        ws_materials.cell(row=row, column=5, value=material.unit)
        ws_materials.cell(row=row, column=6, value=float(material.cost_price_without_vat))
        ws_materials.cell(row=row, column=7, value=float(material.actual_price_without_vat))
        ws_materials.cell(row=row, column=8, value=float(material.calculated_price_without_vat))
        ws_materials.cell(row=row, column=9, value=float(material.client_price_without_vat))
        ws_materials.cell(row=row, column=10, value=float(material.cost_price_with_vat))
        ws_materials.cell(row=row, column=11, value=float(material.actual_price_with_vat))
        ws_materials.cell(row=row, column=12, value=float(material.calculated_price_with_vat))
        ws_materials.cell(row=row, column=13, value=float(material.client_price_with_vat))
        row += 1
    
    # === ЛИСТ: Шаблон для импорта ===
    _create_import_template(ws_template)
    
    # Автоподбор ширины колонок
    for ws in [ws_info, ws_structure, ws_works, ws_materials, ws_template]:
        for column in ws.columns:
            max_length = 0
            column = [cell for cell in column]
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[get_column_letter(column[0].column)].width = adjusted_width
    
    # Создаем HTTP ответ
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    
    # Формируем безопасное имя файла без кириллицы
    date_str = smr.created_at.strftime("%Y%m%d") if smr.created_at else "nodate"
    filename = f"SMR_Project_{smr.pk}_{date_str}.xlsx"
    
    # Устанавливаем заголовки для принудительного скачивания
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    
    # Сохраняем workbook в response
    wb.save(response)
    
    return response

"""Создает шаблон для импорта проекта"""
def _create_import_template(ws):
    ws['A1'] = "ШАБЛОН ДЛЯ ИМПОРТА ПРОЕКТА СМР"
    ws['A1'].font = Font(bold=True, size=14, color="FFFFFF")
    ws['A1'].fill = PatternFill(start_color="E67E22", end_color="E67E22", fill_type="solid")
    
    # Инструкции
    instructions = [
        "ИНСТРУКЦИЯ ПО ЗАПОЛНЕНИЮ:",
        "",
        "1. Заполните лист 'Проект' с основной информацией о проекте",
        "2. Заполните лист 'Структура' согласно иерархии:",
        "   Уровень 1: Разделы",
        "   Уровень 2: Подразделы (опционально) или Виды работ",
        "   Уровень 3: Виды работ (если есть подразделы) или Подвиды работ",
        "   Уровень 4: Подвиды работ (если есть подразделы)",
        "3. Заполните листы 'Работы' и 'Материалы' с детальной информацией",
        "4. Сохраните файл и используйте кнопку 'Загрузить проект из Excel'",
        "",
        "ВАЖНО:",
        "- Не изменяйте названия листов",
        "- Не удаляйте заголовки колонок",
        "- Уровни должны идти по порядку (1,2,3,4)",
        "- Все цены указывайте в рублях",
        "- Дата в формате ДД.ММ.ГГГГ"
    ]
    
    for row, instruction in enumerate(instructions, start=3):
        ws[f'A{row}'] = instruction
        if instruction.startswith(("ИНСТРУКЦИЯ", "ВАЖНО:")):
            ws[f'A{row}'].font = Font(bold=True)
    
    # Создаем дополнительные листы в шаблоне
    wb = ws.parent
    
    # Лист для информации о проекте
    ws_project = wb.create_sheet("Проект")
    project_template = [
        ["Параметр", "Значение"],
        ["Название проекта", ""],
        ["Описание", ""],
        ["Адрес объекта", ""],
        ["Дата начала", "01.01.2025"],
        ["Статус", "planning"],
    ]
    
    for row, (param, value) in enumerate(project_template, start=1):
        ws_project[f'A{row}'] = param
        ws_project[f'B{row}'] = value
        if row == 1:
            ws_project[f'A{row}'].font = Font(bold=True)
            ws_project[f'B{row}'].font = Font(bold=True)
    
    # Лист для структуры
    ws_struct = wb.create_sheet("Структура")
    struct_headers = [
        "Уровень", "Тип", "Название", "Описание", "Единица", "Родительский элемент"
    ]
    
    for col, header in enumerate(struct_headers, start=1):
        cell = ws_struct.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
    
    # Примеры структуры
    struct_examples = [
        [1, "Раздел", "Земляные работы", "Разработка грунта и планировка", "", ""],
        [2, "Подраздел", "Котлован", "Разработка котлована под фундамент", "", "Земляные работы"],
        [3, "Вид работ", "Разработка грунта", "Механизированная разработка грунта", "м3", "Котлован"],
        [4, "Подвид работ", "Разработка экскаватором", "Разработка грунта экскаватором", "м3", "Разработка грунта"],
    ]
    
    for row, example in enumerate(struct_examples, start=2):
        for col, value in enumerate(example, start=1):
            ws_struct.cell(row=row, column=col, value=value)
    
    # Лист для работ
    ws_works_template = wb.create_sheet("Работы")
    works_headers = [
        "Название работы", "Родительский элемент", "Количество", "Единица",
        "Себестоимость без НДС", "Себестоимость с НДС", "Клиентская без НДС", "Клиентская с НДС"
    ]
    
    for col, header in enumerate(works_headers, start=1):
        cell = ws_works_template.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
    
    # Лист для материалов
    ws_materials_template = wb.create_sheet("Материалы")
    materials_headers = [
        "Название материала", "Родительский элемент", "Количество", "Единица",
        "Себестоимость без НДС", "Себестоимость с НДС", "Клиентская без НДС", "Клиентская с НДС"
    ]
    
    for col, header in enumerate(materials_headers, start=1):
        cell = ws_materials_template.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)

"""Импорт проекта из Excel файла"""
@login_required
def import_project_from_excel(request):
    if request.method == 'POST' and request.FILES.get('excel_file'):
        try:
            excel_file = request.FILES['excel_file']
            
            # Сохраняем временно файл
            file_content = excel_file.read()
            wb = load_workbook(io.BytesIO(file_content))
            
            # Проверяем наличие необходимых листов
            required_sheets = ['Проект', 'Структура']
            missing_sheets = [sheet for sheet in required_sheets if sheet not in wb.sheetnames]
            
            if missing_sheets:
                messages.error(
                    request, 
                    f'В файле отсутствуют обязательные листы: {", ".join(missing_sheets)}'
                )
                return redirect('production:smr_list')
            
            # Импортируем проект
            project = _import_project_data(wb)
            
            messages.success(
                request, 
                f'Проект "{project.name}" успешно импортирован из Excel файла!'
            )
            return redirect('production:smr_detail', pk=project.pk)
            
        except Exception as e:
            messages.error(
                request, 
                f'Ошибка при импорте файла: {str(e)}'
            )
            return redirect('production:smr_list')
    
    # GET запрос - показываем форму
    context = {
        'title': 'Импорт проекта из Excel'
    }
    return render(request, 'production/import_project.html', context)

"""Импортирует данные проекта из Excel файла"""
def _import_project_data(wb):
    # Импорт основной информации о проекте
    ws_project = wb['Проект']
    project_data = {}
    
    for row in ws_project.iter_rows(min_row=2, values_only=True):
        if row[0] and row[1]:
            param = row[0].lower().replace(' ', '_')
            if param == 'название_проекта':
                project_data['name'] = row[1]
            elif param == 'описание':
                project_data['description'] = row[1]
            elif param == 'адрес_объекта':
                project_data['address'] = row[1]
            elif param == 'дата_начала':
                # Преобразование даты из Excel
                from datetime import datetime
                if isinstance(row[1], str):
                    try:
                        project_data['start_date'] = datetime.strptime(row[1], '%d.%m.%Y').date()
                    except:
                        project_data['start_date'] = datetime.now().date()
                else:
                    project_data['start_date'] = row[1] if row[1] else datetime.now().date()
            elif param == 'статус':
                project_data['status'] = row[1]
    
    # Создаем проект
    project = СМР.objects.create(**project_data)
    
    # Импорт структуры
    ws_structure = wb['Структура']
    structure_map = {}  # Для отслеживания созданных элементов
    
    for row in ws_structure.iter_rows(min_row=2, values_only=True):
        if not row[0] or not row[1] or not row[2]:  # Пропускаем пустые строки
            continue
            
        level = int(row[0])
        type_name = row[1]
        name = row[2]
        description = row[3] or ""
        unit = row[4] or ""
        parent_name = row[5] or ""
        
        if level == 1 and type_name == "Раздел":
            section = Section.objects.create(
                project=project,
                name=name,
                description=description
            )
            structure_map[name] = section
            
        elif level == 2:
            if type_name == "Подраздел":
                parent_section = structure_map.get(parent_name)
                if parent_section:
                    subsection = Subsection.objects.create(
                        section=parent_section,
                        name=name,
                        description=description
                    )
                    structure_map[name] = subsection
                    
            elif type_name == "Вид работ":
                parent = structure_map.get(parent_name)
                if isinstance(parent, Section):
                    work_type = WorkType.objects.create(
                        section=parent,
                        name=name,
                        description=description,
                        unit=unit
                    )
                    structure_map[name] = work_type
                    
        elif level == 3 and type_name == "Вид работ":
            parent = structure_map.get(parent_name)
            if isinstance(parent, Subsection):
                work_type = WorkType.objects.create(
                    subsection=parent,
                    name=name,
                    description=description,
                    unit=unit
                )
                structure_map[name] = work_type
                
        elif type_name == "Подвид работ":
            parent = structure_map.get(parent_name)
            if isinstance(parent, WorkType):
                work_subtype = WorkSubtype.objects.create(
                    work_type=parent,
                    name=name,
                    description=description,
                    unit=unit
                )
                structure_map[name] = work_subtype
    
    # Импорт работ (если есть лист)
    if 'Работы' in wb.sheetnames:
        ws_works = wb['Работы']
        for row in ws_works.iter_rows(min_row=2, values_only=True):
            if not row[0] or not row[1]:  # Пропускаем пустые строки
                continue
                
            work_name = row[0]
            parent_name = row[1]
            quantity = Decimal(str(row[2])) if row[2] else Decimal('1.0')
            unit = row[3] or "шт"
            cost_without_vat = Decimal(str(row[4])) if row[4] else Decimal('0.0')
            cost_with_vat = Decimal(str(row[5])) if row[5] else Decimal('0.0')
            client_without_vat = Decimal(str(row[6])) if row[6] else Decimal('0.0')
            client_with_vat = Decimal(str(row[7])) if row[7] else Decimal('0.0')
            
            parent = structure_map.get(parent_name)
            if isinstance(parent, WorkType):
                Work.objects.create(
                    work_type=parent,
                    name=work_name,
                    quantity=quantity,
                    unit=unit,
                    cost_price_without_vat=cost_without_vat,
                    cost_price_with_vat=cost_with_vat,
                    client_price_without_vat=client_without_vat,
                    client_price_with_vat=client_with_vat,
                    actual_price_without_vat=cost_without_vat,
                    actual_price_with_vat=cost_with_vat,
                    calculated_price_without_vat=client_without_vat,
                    calculated_price_with_vat=client_with_vat,
                )
            elif isinstance(parent, WorkSubtype):
                Work.objects.create(
                    work_subtype=parent,
                    name=work_name,
                    quantity=quantity,
                    unit=unit,
                    cost_price_without_vat=cost_without_vat,
                    cost_price_with_vat=cost_with_vat,
                    client_price_without_vat=client_without_vat,
                    client_price_with_vat=client_with_vat,
                    actual_price_without_vat=cost_without_vat,
                    actual_price_with_vat=cost_with_vat,
                    calculated_price_without_vat=client_without_vat,
                    calculated_price_with_vat=client_with_vat,
                )
    
    # Импорт материалов (если есть лист)
    if 'Материалы' in wb.sheetnames:
        ws_materials = wb['Материалы']
        for row in ws_materials.iter_rows(min_row=2, values_only=True):
            if not row[0] or not row[1]:  # Пропускаем пустые строки
                continue
                
            material_name = row[0]
            parent_name = row[1]
            quantity = Decimal(str(row[2])) if row[2] else Decimal('1.0')
            unit = row[3] or "шт"
            cost_without_vat = Decimal(str(row[4])) if row[4] else Decimal('0.0')
            cost_with_vat = Decimal(str(row[5])) if row[5] else Decimal('0.0')
            client_without_vat = Decimal(str(row[6])) if row[6] else Decimal('0.0')
            client_with_vat = Decimal(str(row[7])) if row[7] else Decimal('0.0')
            
            parent = structure_map.get(parent_name)
            if isinstance(parent, WorkType):
                WorkMaterial.objects.create(
                    work_type=parent,
                    name=material_name,
                    quantity=quantity,
                    unit=unit,
                    cost_price_without_vat=cost_without_vat,
                    cost_price_with_vat=cost_with_vat,
                    client_price_without_vat=client_without_vat,
                    client_price_with_vat=client_with_vat,
                    actual_price_without_vat=cost_without_vat,
                    actual_price_with_vat=cost_with_vat,
                    calculated_price_without_vat=client_without_vat,
                    calculated_price_with_vat=client_with_vat,
                )
            elif isinstance(parent, WorkSubtype):
                WorkMaterial.objects.create(
                    work_subtype=parent,
                    name=material_name,
                    quantity=quantity,
                    unit=unit,
                    cost_price_without_vat=cost_without_vat,
                    cost_price_with_vat=cost_with_vat,
                    client_price_without_vat=client_without_vat,
                    client_price_with_vat=client_with_vat,
                    actual_price_without_vat=cost_without_vat,
                    actual_price_with_vat=cost_with_vat,
                    calculated_price_without_vat=client_without_vat,
                    calculated_price_with_vat=client_with_vat,
                )
    
    return project

"""Скачивание шаблона для импорта"""
@login_required
def download_import_template(request):
    wb = Workbook()
    wb.remove(wb.active)
    
    ws_template = wb.create_sheet("Инструкция")
    _create_import_template(ws_template)
    
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    
    # Безопасное имя файла без кириллицы
    filename = "SMR_Import_Template.xlsx"
    
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    
    wb.save(response)
    return response


"""Удаление работы"""
@login_required
def work_delete(request, pk):
    work = get_object_or_404(Work, pk=pk)
    
    # Определяем проект
    if work.work_type:
        if work.work_type.section:
            project = work.work_type.section.project
        elif work.work_type.subsection:
            project = work.work_type.subsection.section.project
        else:
            project = СМР.objects.first()
    elif work.work_subtype:
        if work.work_subtype.work_type.section:
            project = work.work_subtype.work_type.section.project
        elif work.work_subtype.work_type.subsection:
            project = work.work_subtype.work_type.subsection.section.project
        else:
            project = СМР.objects.first()
    else:
        project = СМР.objects.first()
    
    if request.method == 'POST':
        work_name = work.name
        work.delete()
        messages.success(
            request, 
            f'Работа "{work_name}" успешно удалена!'
        )
        return redirect('production:smr_detail', pk=project.pk)
    
    context = {
        'object': work,
        'object_type': 'работа',
        'project': project,
        'total_cost': work.get_total_cost('client_price'),
        'title': f'Удаление работы: {work.name}'
    }
    return render(request, 'production/confirm_delete.html', context)

"""Удаление материала"""
@login_required
def work_material_delete(request, pk):
    material = get_object_or_404(WorkMaterial, pk=pk)
    
    # Определяем проект
    if material.work_type:
        if material.work_type.section:
            project = material.work_type.section.project
        elif material.work_type.subsection:
            project = material.work_type.subsection.section.project
        else:
            project = СМР.objects.first()
    elif material.work_subtype:
        if material.work_subtype.work_type.section:
            project = material.work_subtype.work_type.section.project
        elif material.work_subtype.work_type.subsection:
            project = material.work_subtype.work_type.subsection.section.project
        else:
            project = СМР.objects.first()
    else:
        project = СМР.objects.first()
    
    if request.method == 'POST':
        material_name = material.name
        material.delete()
        messages.success(
            request, 
            f'Материал "{material_name}" успешно удален!'
        )
        return redirect('production:smr_detail', pk=project.pk)
    
    context = {
        'object': material,
        'object_type': 'материал',
        'project': project,
        'total_cost': material.get_total_cost('client_price'),
        'title': f'Удаление материала: {material.name}'
    }
    return render(request, 'production/confirm_delete.html', context)
