from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.http import JsonResponse
from django.db.models import Q, Sum, Count, F, Avg
from django.core.paginator import Paginator
from datetime import date
from .models import *
from .forms import ProjectPForm, TechnicalDocumentForm, DrawingForm, SpecificationForm, QualityControlForm, ProjectSectionForm, StructuralElementForm, ElementMaterialForm
from production.models import СМР, WorkOrder


@login_required
def pto_dashboard(request):
    """Дашборд ПТО (Проектно-технический отдел)"""
    # Статистика технических документов
    total_documents = TechnicalDocument.objects.count()
    approved_documents = TechnicalDocument.objects.filter(status='approved').count()
    pending_documents = TechnicalDocument.objects.filter(status='review').count()
    draft_documents = TechnicalDocument.objects.filter(status='draft').count()
    
    # Статистика по типам документов
    documents_by_type = TechnicalDocument.objects.values('document_type').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Статистика чертежей
    total_drawings = Drawing.objects.count()
    drawings_by_type = Drawing.objects.values('drawing_type').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Статистика спецификаций
    total_specifications = Specification.objects.count()
    specifications_by_type = Specification.objects.values('specification_type').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Статистика контроля качества
    total_qc = QualityControl.objects.count()
    pending_qc = QualityControl.objects.filter(status='pending').count()
    in_progress_qc = QualityControl.objects.filter(status='in_progress').count()
    passed_qc = QualityControl.objects.filter(status='passed').count()
    failed_qc = QualityControl.objects.filter(status='failed').count()
    
    # Процент успешных проверок качества
    if total_qc > 0:
        qc_success_rate = (passed_qc / total_qc) * 100
    else:
        qc_success_rate = 0
    
    # Последние записи
    recent_documents = TechnicalDocument.objects.order_by('-created_at')[:5]
    recent_drawings = Drawing.objects.order_by('-created_at')[:5]
    recent_specifications = Specification.objects.order_by('-created_at')[:5]
    recent_qc = QualityControl.objects.order_by('-created_at')[:5]
    
    # Проекты-П с наибольшим количеством документов
    projects_with_docs = ProjectP.objects.annotate(
        doc_count=Count('project_documentation') + Count('working_documentation') + Count('executive_documentation') + Count('permit_documentation'),
        drawing_count=Count('drawing'),
        spec_count=Count('specification'),
        qc_count=Count('qualitycontrol')
    ).order_by('-doc_count')[:6]
    
    # Статистика по проектам-П
    total_projects = ProjectP.objects.count()
    projects_with_documents = ProjectP.objects.filter(
        Q(project_documentation__isnull=False) | 
        Q(working_documentation__isnull=False) | 
        Q(executive_documentation__isnull=False) | 
        Q(permit_documentation__isnull=False) |
        Q(drawing__isnull=False) | 
        Q(specification__isnull=False) | 
        Q(qualitycontrol__isnull=False)
    ).distinct().count()
    
    context = {
        # Технические документы
        'total_documents': total_documents,
        'approved_documents': approved_documents,
        'pending_documents': pending_documents,
        'draft_documents': draft_documents,
        'documents_by_type': documents_by_type,
        
        # Чертежи
        'total_drawings': total_drawings,
        'drawings_by_type': drawings_by_type,
        
        # Спецификации
        'total_specifications': total_specifications,
        'specifications_by_type': specifications_by_type,
        
        # Контроль качества
        'total_qc': total_qc,
        'pending_qc': pending_qc,
        'in_progress_qc': in_progress_qc,
        'passed_qc': passed_qc,
        'failed_qc': failed_qc,
        'qc_success_rate': round(qc_success_rate, 1),
        
        # Проекты
        'total_projects': total_projects,
        'projects_with_documents': projects_with_documents,
        'projects_with_docs': projects_with_docs,
        
        # Последние записи
        'recent_documents': recent_documents,
        'recent_drawings': recent_drawings,
        'recent_specifications': recent_specifications,
        'recent_qc': recent_qc,
        
        'title': 'ПТО'
    }
    return render(request, 'pto/dashboard.html', context)


@login_required
def technical_document_list(request):
    """Список технических документов"""
    documents = TechnicalDocument.objects.all()
    
    # Фильтрация
    document_type_filter = request.GET.get('document_type')
    if document_type_filter:
        documents = documents.filter(document_type=document_type_filter)
    
    status_filter = request.GET.get('status')
    if status_filter:
        documents = documents.filter(status=status_filter)
    
    project_filter = request.GET.get('project')
    if project_filter:
        documents = documents.filter(project_id=project_filter)
    
    # Поиск
    search = request.GET.get('search')
    if search:
        documents = documents.filter(
            Q(title__icontains=search) | 
            Q(description__icontains=search) |
            Q(project__name__icontains=search)
        )
    
    paginator = Paginator(documents, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Технические документы'
    }
    return render(request, 'pto/technical_document_list.html', context)


@login_required
def technical_document_detail(request, pk):
    """Детальная информация о техническом документе"""
    document = get_object_or_404(TechnicalDocument, pk=pk)
    
    context = {
        'document': document,
        'title': f'Документ: {document.title}'
    }
    return render(request, 'pto/technical_document_detail.html', context)


@login_required
def drawing_list(request):
    """Список чертежей"""
    drawings = Drawing.objects.all()
    
    # Фильтрация
    drawing_type_filter = request.GET.get('drawing_type')
    if drawing_type_filter:
        drawings = drawings.filter(drawing_type=drawing_type_filter)
    
    project_filter = request.GET.get('project')
    if project_filter:
        drawings = drawings.filter(project_id=project_filter)
    
    # Поиск
    search = request.GET.get('search')
    if search:
        drawings = drawings.filter(
            Q(title__icontains=search) | 
            Q(drawing_number__icontains=search) |
            Q(description__icontains=search) |
            Q(project__name__icontains=search)
        )
    
    paginator = Paginator(drawings, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Чертежи'
    }
    return render(request, 'pto/drawing_list.html', context)


@login_required
def drawing_detail(request, pk):
    """Детальная информация о чертеже"""
    drawing = get_object_or_404(Drawing, pk=pk)
    
    context = {
        'drawing': drawing,
        'title': f'Чертеж: {drawing.drawing_number}'
    }
    return render(request, 'pto/drawing_detail.html', context)


@login_required
def specification_list(request):
    """Список спецификаций"""
    specifications = Specification.objects.all()
    
    # Фильтрация
    specification_type_filter = request.GET.get('specification_type')
    if specification_type_filter:
        specifications = specifications.filter(specification_type=specification_type_filter)
    
    project_filter = request.GET.get('project')
    if project_filter:
        specifications = specifications.filter(project_id=project_filter)
    
    # Поиск
    search = request.GET.get('search')
    if search:
        specifications = specifications.filter(
            Q(title__icontains=search) | 
            Q(description__icontains=search) |
            Q(project__name__icontains=search)
        )
    
    paginator = Paginator(specifications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Спецификации'
    }
    return render(request, 'pto/specification_list.html', context)


@login_required
def specification_detail(request, pk):
    """Детальная информация о спецификации"""
    specification = get_object_or_404(Specification, pk=pk)
    items = specification.specificationitem_set.all()
    
    # Общая стоимость спецификации
    total_cost = items.aggregate(total=Sum('total_price'))['total'] or 0
    
    context = {
        'specification': specification,
        'items': items,
        'total_cost': total_cost,
        'title': f'Спецификация: {specification.title}'
    }
    return render(request, 'pto/specification_detail.html', context)


@login_required
def quality_control_list(request):
    """Список контроля качества"""
    qc_list = QualityControl.objects.all()
    
    # Фильтрация
    qc_type_filter = request.GET.get('qc_type')
    if qc_type_filter:
        qc_list = qc_list.filter(qc_type=qc_type_filter)
    
    status_filter = request.GET.get('status')
    if status_filter:
        qc_list = qc_list.filter(status=status_filter)
    
    project_filter = request.GET.get('project')
    if project_filter:
        qc_list = qc_list.filter(project_id=project_filter)
    
    # Поиск
    search = request.GET.get('search')
    if search:
        qc_list = qc_list.filter(
            Q(title__icontains=search) | 
            Q(description__icontains=search) |
            Q(project__name__icontains=search)
        )
    
    paginator = Paginator(qc_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Контроль качества'
    }
    return render(request, 'pto/quality_control_list.html', context)


@login_required
def quality_control_detail(request, pk):
    """Детальная информация о контроле качества"""
    qc = get_object_or_404(QualityControl, pk=pk)
    
    context = {
        'qc': qc,
        'title': f'Контроль качества: {qc.title}'
    }
    return render(request, 'pto/quality_control_detail.html', context)


# Views для проектов-П
@login_required
def project_list(request):
    """Список проектов-П"""
    projects = ProjectP.objects.all()
    
    # Фильтрация
    status_filter = request.GET.get('status')
    if status_filter:
        projects = projects.filter(status=status_filter)
    
    # Поиск
    search = request.GET.get('search')
    if search:
        projects = projects.filter(
            Q(name__icontains=search) | 
            Q(description__icontains=search) |
            Q(smr__name__icontains=search)
        )
    
    paginator = Paginator(projects, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'title': 'Проекты-П'
    }
    return render(request, 'pto/project_list.html', context)


@login_required
def project_create(request):
    """Создание нового проекта-П"""
    if request.method == 'POST':
        form = ProjectPForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.created_by = request.user
            
            # Всегда создаем новый СМР с тем же названием
            smr = СМР.objects.create(
                name=project.name,
                description=f"СМР для проекта-П: {project.name}",
                address="Адрес будет указан позже",
                start_date=date.today(),
                status='planning',
                created_by=request.user
            )
            project.smr = smr
            project.save()
            
            messages.success(request, f'Проект-П "{project.name}" и СМР "{smr.name}" успешно созданы!')
            return redirect('pto:project_detail', pk=project.pk)
    else:
        form = ProjectPForm()
    
    context = {
        'form': form,
        'title': 'Создание проекта-П'
    }
    return render(request, 'pto/project_form.html', context)


@login_required
def project_detail(request, pk):
    """Детальная информация о проекте-П"""
    project = get_object_or_404(ProjectP, pk=pk)
    
    # Получаем связанные документы
    documents = project.technicaldocument_set.all()
    drawings = project.drawing_set.all()
    specifications = project.specification_set.all()
    quality_controls = project.qualitycontrol_set.all()
    
    # Получаем разделы проекта с конструктивными элементами и материалами
    # Временно отключено до применения миграции
    # sections = project.sections.prefetch_related(
    #     'structural_elements__materials'
    # ).all()
    sections = []
    
    context = {
        'project': project,
        'documents': documents,
        'drawings': drawings,
        'specifications': specifications,
        'quality_controls': quality_controls,
        'sections': sections,
        'title': f'Проект-П: {project.name}'
    }
    return render(request, 'pto/project_detail.html', context)


@login_required
def project_edit(request, pk):
    """Редактирование проекта-П"""
    project = get_object_or_404(ProjectP, pk=pk)
    
    if request.method == 'POST':
        form = ProjectPForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, f'Проект-П "{project.name}" успешно обновлен!')
            return redirect('pto:project_detail', pk=project.pk)
    else:
        form = ProjectPForm(instance=project)
    
    context = {
        'form': form,
        'project': project,
        'title': f'Редактирование проекта-П: {project.name}'
    }
    return render(request, 'pto/project_form.html', context)


@login_required
def project_delete(request, pk):
    """Удаление проекта-П"""
    project = get_object_or_404(ProjectP, pk=pk)
    
    if request.method == 'POST':
        project_name = project.name
        project.delete()
        messages.success(request, f'Проект-П "{project_name}" успешно удален!')
        return redirect('pto:project_list')
    
    context = {
        'project': project,
        'title': f'Удаление проекта-П: {project.name}'
    }
    return render(request, 'pto/project_confirm_delete.html', context)


# Views для управления структурой проекта-П
@login_required
def project_structure(request, project_pk):
    """Страница управления структурой проекта-П"""
    project = get_object_or_404(ProjectP, pk=project_pk)
    
    # Временно отключаем функциональность до создания таблиц
    messages.warning(request, 'Функция управления структурой проекта временно недоступна. Необходимо создать таблицы базы данных.')
    return redirect('pto:project_detail', pk=project.pk)
    
    # Раскомментировать после создания таблиц:
    # sections = project.sections.prefetch_related(
    #     'structural_elements__materials'
    # ).all()
    # 
    # context = {
    #     'project': project,
    #     'sections': sections,
    #     'title': f'Структура проекта-П: {project.name}'
    # }
    # return render(request, 'pto/project_structure.html', context)


@login_required
def section_create(request, project_pk):
    """Создание нового раздела проекта-П"""
    project = get_object_or_404(ProjectP, pk=project_pk)
    
    # Временно отключаем функциональность до создания таблиц
    messages.warning(request, 'Функция управления структурой проекта временно недоступна. Необходимо создать таблицы базы данных.')
    return redirect('pto:project_detail', pk=project.pk)
    
    # Раскомментировать после создания таблиц:
    # if request.method == 'POST':
    #     form = ProjectSectionForm(request.POST)
    #     if form.is_valid():
    #         section = form.save(commit=False)
    #         section.project = project
    #         section.save()
    #         messages.success(request, f'Раздел "{section.name}" успешно создан!')
    #         return redirect('pto:project_structure', project_pk=project.pk)
    # else:
    #     form = ProjectSectionForm()
    # 
    # context = {
    #     'form': form,
    #     'project': project,
    #     'title': f'Создание раздела для проекта-П: {project.name}'
    # }
    # return render(request, 'pto/section_form.html', context)


@login_required
def section_edit(request, project_pk, pk):
    """Редактирование раздела проекта-П"""
    project = get_object_or_404(ProjectP, pk=project_pk)
    section = get_object_or_404(ProjectSection, pk=pk, project=project)
    
    if request.method == 'POST':
        form = ProjectSectionForm(request.POST, instance=section)
        if form.is_valid():
            form.save()
            messages.success(request, f'Раздел "{section.name}" успешно обновлен!')
            return redirect('pto:project_structure', project_pk=project.pk)
    else:
        form = ProjectSectionForm(instance=section)
    
    context = {
        'form': form,
        'project': project,
        'section': section,
        'title': f'Редактирование раздела: {section.name}'
    }
    return render(request, 'pto/section_form.html', context)


@login_required
def section_delete(request, project_pk, pk):
    """Удаление раздела проекта-П"""
    project = get_object_or_404(ProjectP, pk=project_pk)
    section = get_object_or_404(ProjectSection, pk=pk, project=project)
    
    if request.method == 'POST':
        section_name = section.name
        section.delete()
        messages.success(request, f'Раздел "{section_name}" успешно удален!')
        return redirect('pto:project_structure', project_pk=project.pk)
    
    context = {
        'project': project,
        'section': section,
        'title': f'Удаление раздела: {section.name}'
    }
    return render(request, 'pto/section_confirm_delete.html', context)


@login_required
def element_create(request, project_pk, section_pk):
    """Создание нового конструктивного элемента"""
    project = get_object_or_404(ProjectP, pk=project_pk)
    section = get_object_or_404(ProjectSection, pk=section_pk, project=project)
    
    if request.method == 'POST':
        form = StructuralElementForm(request.POST)
        if form.is_valid():
            element = form.save(commit=False)
            element.section = section
            element.save()
            messages.success(request, f'Конструктивный элемент "{element.name}" успешно создан!')
            return redirect('pto:project_structure', project_pk=project.pk)
    else:
        form = StructuralElementForm()
    
    context = {
        'form': form,
        'project': project,
        'section': section,
        'title': f'Создание конструктивного элемента для раздела: {section.name}'
    }
    return render(request, 'pto/element_form.html', context)


@login_required
def element_edit(request, project_pk, section_pk, pk):
    """Редактирование конструктивного элемента"""
    project = get_object_or_404(ProjectP, pk=project_pk)
    section = get_object_or_404(ProjectSection, pk=section_pk, project=project)
    element = get_object_or_404(StructuralElement, pk=pk, section=section)
    
    if request.method == 'POST':
        form = StructuralElementForm(request.POST, instance=element)
        if form.is_valid():
            form.save()
            messages.success(request, f'Конструктивный элемент "{element.name}" успешно обновлен!')
            return redirect('pto:project_structure', project_pk=project.pk)
    else:
        form = StructuralElementForm(instance=element)
    
    context = {
        'form': form,
        'project': project,
        'section': section,
        'element': element,
        'title': f'Редактирование конструктивного элемента: {element.name}'
    }
    return render(request, 'pto/element_form.html', context)


@login_required
def element_delete(request, project_pk, section_pk, pk):
    """Удаление конструктивного элемента"""
    project = get_object_or_404(ProjectP, pk=project_pk)
    section = get_object_or_404(ProjectSection, pk=section_pk, project=project)
    element = get_object_or_404(StructuralElement, pk=pk, section=section)
    
    if request.method == 'POST':
        element_name = element.name
        element.delete()
        messages.success(request, f'Конструктивный элемент "{element_name}" успешно удален!')
        return redirect('pto:project_structure', project_pk=project.pk)
    
    context = {
        'project': project,
        'section': section,
        'element': element,
        'title': f'Удаление конструктивного элемента: {element.name}'
    }
    return render(request, 'pto/element_confirm_delete.html', context)


@login_required
def material_create(request, project_pk, section_pk, element_pk):
    """Создание нового материала элемента"""
    project = get_object_or_404(ProjectP, pk=project_pk)
    section = get_object_or_404(ProjectSection, pk=section_pk, project=project)
    element = get_object_or_404(StructuralElement, pk=element_pk, section=section)
    
    if request.method == 'POST':
        form = ElementMaterialForm(request.POST)
        if form.is_valid():
            material = form.save(commit=False)
            material.element = element
            material.save()
            messages.success(request, f'Материал "{material.name}" успешно добавлен!')
            return redirect('pto:project_structure', project_pk=project.pk)
    else:
        form = ElementMaterialForm()
    
    context = {
        'form': form,
        'project': project,
        'section': section,
        'element': element,
        'title': f'Добавление материала для элемента: {element.name}'
    }
    return render(request, 'pto/material_form.html', context)


@login_required
def material_edit(request, project_pk, section_pk, element_pk, pk):
    """Редактирование материала элемента"""
    project = get_object_or_404(ProjectP, pk=project_pk)
    section = get_object_or_404(ProjectSection, pk=section_pk, project=project)
    element = get_object_or_404(StructuralElement, pk=element_pk, section=section)
    material = get_object_or_404(ElementMaterial, pk=pk, element=element)
    
    if request.method == 'POST':
        form = ElementMaterialForm(request.POST, instance=material)
        if form.is_valid():
            form.save()
            messages.success(request, f'Материал "{material.name}" успешно обновлен!')
            return redirect('pto:project_structure', project_pk=project.pk)
    else:
        form = ElementMaterialForm(instance=material)
    
    context = {
        'form': form,
        'project': project,
        'section': section,
        'element': element,
        'material': material,
        'title': f'Редактирование материала: {material.name}'
    }
    return render(request, 'pto/material_form.html', context)


@login_required
def material_delete(request, project_pk, section_pk, element_pk, pk):
    """Удаление материала элемента"""
    project = get_object_or_404(ProjectP, pk=project_pk)
    section = get_object_or_404(ProjectSection, pk=section_pk, project=project)
    element = get_object_or_404(StructuralElement, pk=element_pk, section=section)
    material = get_object_or_404(ElementMaterial, pk=pk, element=element)
    
    if request.method == 'POST':
        material_name = material.name
        material.delete()
        messages.success(request, f'Материал "{material_name}" успешно удален!')
        return redirect('pto:project_structure', project_pk=project.pk)
    
    context = {
        'project': project,
        'section': section,
        'element': element,
        'material': material,
        'title': f'Удаление материала: {material.name}'
    }
    return render(request, 'pto/material_confirm_delete.html', context)
