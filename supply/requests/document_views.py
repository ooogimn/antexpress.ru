from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import SupplyRequestItem, RequestItemDocument


@login_required
def upload_document(request, item_pk):
    """Загрузка документа к позиции заявки"""
    item = get_object_or_404(SupplyRequestItem, pk=item_pk)
    
    # Проверяем права
    if not item.request.can_edit(request.user):
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'error': 'Нет прав для загрузки документов'}, status=403)
        messages.error(request, 'Нет прав для загрузки документов')
        return redirect('supply:requests:request_detail', pk=item.request.pk)
    
    if request.method == 'POST':
        document_type = request.POST.get('document_type')
        title = request.POST.get('title')
        notes = request.POST.get('notes', '')
        file = request.FILES.get('file')
        
        if not all([document_type, title, file]):
            error_msg = 'Заполните все обязательные поля'
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': error_msg}, status=400)
            messages.error(request, error_msg)
            return render(request, 'supply/requests/upload_document.html', {
                'item': item,
                'title': f'Загрузка документа - {item.tmc.name}'
            })
        
        # Проверяем тип файла
        allowed_extensions = ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'jpg', 'jpeg', 'png', 'gif']
        file_ext = file.name.split('.')[-1].lower()
        if file_ext not in allowed_extensions:
            error_msg = f'Недопустимый тип файла. Разрешенные: {", ".join(allowed_extensions)}'
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': error_msg}, status=400)
            messages.error(request, error_msg)
            return render(request, 'supply/requests/upload_document.html', {
                'item': item,
                'title': f'Загрузка документа - {item.tmc.name}'
            })
        
        # Создаем документ
        document = RequestItemDocument.objects.create(
            item=item,
            document_type=document_type,
            title=title,
            file=file,
            notes=notes,
            uploaded_by=request.user
        )
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'document': {
                    'id': document.id,
                    'title': document.title,
                    'type': document.get_document_type_display(),
                    'file_url': document.file.url,
                    'icon': document.get_file_icon(),
                    'uploaded_at': document.uploaded_at.strftime('%d.%m.%Y %H:%M')
                }
            })
        
        messages.success(request, 'Документ успешно загружен')
        return redirect('supply:requests:request_detail', pk=item.request.pk)
    
    context = {
        'item': item,
        'document_types': RequestItemDocument.DOCUMENT_TYPE_CHOICES,
        'title': f'Загрузка документа - {item.tmc.name}'
    }
    return render(request, 'supply/requests/upload_document.html', context)


@login_required 
def delete_document(request, document_pk):
    """Удаление документа"""
    document = get_object_or_404(RequestItemDocument, pk=document_pk)
    
    # Проверяем права
    if not document.item.request.can_edit(request.user):
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'error': 'Нет прав для удаления документа'}, status=403)
        messages.error(request, 'Нет прав для удаления документа')
        return redirect('supply:requests:request_detail', pk=document.item.request.pk)
    
    if request.method == 'POST':
        request_pk = document.item.request.pk
        document.delete()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True})
        
        messages.success(request, 'Документ успешно удален')
        return redirect('supply:requests:request_detail', pk=request_pk)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'error': 'Метод не поддерживается'}, status=405)
    
    context = {
        'document': document,
        'title': f'Удаление документа - {document.title}'
    }
    return render(request, 'supply/requests/delete_document.html', context)


@login_required
def complete_request(request, pk):
    """Перевод заявки в статус 'Доставляется' если все документы загружены"""
    from .models import SupplyRequest
    
    supply_request = get_object_or_404(SupplyRequest, pk=pk)
    
    # Проверяем права
    if not supply_request.can_edit(request.user):
        messages.error(request, 'Нет прав для завершения заявки.')
        return redirect('supply:requests:request_detail', pk=pk)
    
    if supply_request.status != 'in_progress':
        messages.error(request, 'Только заявки в работе можно завершить.')
        return redirect('supply:requests:request_detail', pk=pk)
    
    if not supply_request.is_fully_documented():
        messages.error(request, 'Не все позиции имеют необходимые документы.')
        return redirect('supply:requests:request_detail', pk=pk)
    
    if request.method == 'POST':
        supply_request.status = 'delivery'
        supply_request.save()
        
        messages.success(request, 'Заявка переведена в статус "Доставляется".')
        return redirect('supply:requests:request_detail', pk=pk)
    
    context = {
        'supply_request': supply_request,
        'title': f'Завершение заявки: {supply_request.number}'
    }
    return render(request, 'supply/requests/complete_request.html', context)
