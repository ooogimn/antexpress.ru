from django import template
from django.template.defaultfilters import filesizeformat
from django.utils import timezone
import os

register = template.Library()

@register.filter
def filesizeformat_total(documents):
    """Подсчитывает общий размер всех документов"""
    total_size = 0
    for doc in documents:
        if doc.file:
            try:
                # Проверяем, есть ли файл на диске
                if hasattr(doc.file, 'size') and doc.file.size:
                    total_size += doc.file.size
                elif hasattr(doc.file, 'storage') and hasattr(doc.file.storage, 'size'):
                    # Альтернативный способ получения размера
                    try:
                        file_size = doc.file.storage.size(doc.file.name)
                        if file_size:
                            total_size += file_size
                    except:
                        pass
            except:
                # Игнорируем ошибки при подсчёте размера
                pass
    
    if total_size == 0:
        return "0 bytes"
    
    return filesizeformat(total_size)

@register.filter
def latest_upload_date(documents):
    """Возвращает дату последней загрузки документа"""
    if not documents:
        return None
    
    latest_doc = None
    latest_date = None
    
    for doc in documents:
        try:
            if doc.upload_date:
                if latest_date is None or doc.upload_date > latest_date:
                    latest_date = doc.upload_date
                    latest_doc = doc
        except:
            # Игнорируем ошибки
            pass
    
    if latest_doc and latest_doc.upload_date:
        return latest_doc.upload_date
    
    return None

@register.filter
def unique_uploaders_count(documents):
    """Подсчитывает количество уникальных пользователей, загружавших документы"""
    if not documents:
        return 0
    
    uploaders = set()
    for doc in documents:
        if doc.uploaded_by:
            try:
                # Добавляем ID пользователя в множество
                uploader_id = getattr(doc.uploaded_by, 'id', None)
                if uploader_id:
                    uploaders.add(uploader_id)
                else:
                    # Альтернативный способ - по username
                    username = getattr(doc.uploaded_by, 'username', None)
                    if username:
                        uploaders.add(username)
            except:
                # Игнорируем ошибки
                pass
    
    return len(uploaders)

@register.filter
def split(value, arg):
    """Разделяет строку по разделителю"""
    if not value:
        return []
    return value.split(arg)

@register.filter
def get_file_icon(filename):
    """Возвращает иконку для типа файла"""
    if not filename:
        return 'fa-file'
    
    name = filename.lower()
    if name.endswith('.pdf'):
        return 'fa-file-pdf'
    elif name.endswith(('.doc', '.docx')):
        return 'fa-file-word'
    elif name.endswith(('.xls', '.xlsx')):
        return 'fa-file-excel'
    elif name.endswith(('.jpg', '.jpeg', '.png', '.gif')):
        return 'fa-file-image'
    elif name.endswith('.txt'):
        return 'fa-file-alt'
    else:
        return 'fa-file'

@register.filter
def can_preview(filename):
    """Проверяет, можно ли предварительно просмотреть файл"""
    if not filename:
        return False
    
    name = filename.lower()
    # Файлы, которые можно просмотреть в браузере
    previewable_extensions = ['.pdf', '.jpg', '.jpeg', '.png', '.gif', '.txt']
    return any(name.endswith(ext) for ext in previewable_extensions)

@register.filter
def get_file_type_color(filename):
    """Возвращает цвет для типа файла"""
    if not filename:
        return 'text-muted'
    
    name = filename.lower()
    if name.endswith('.pdf'):
        return 'text-danger'
    elif name.endswith(('.doc', '.docx')):
        return 'text-primary'
    elif name.endswith(('.xls', '.xlsx')):
        return 'text-success'
    elif name.endswith(('.jpg', '.jpeg', '.png', '.gif')):
        return 'text-info'
    else:
        return 'text-muted'

@register.filter
def previewable_count(documents):
    """Подсчитывает количество документов, которые можно предварительно просмотреть"""
    if not documents:
        return 0
    
    count = 0
    for doc in documents:
        if doc.file:
            try:
                # Проверяем, можно ли предварительно просмотреть файл
                if can_preview(doc.file.name):
                    # Дополнительная проверка - файл должен существовать
                    if hasattr(doc.file, 'storage') and hasattr(doc.file.storage, 'exists'):
                        if doc.file.storage.exists(doc.file.name):
                            count += 1
                    else:
                        # Если не можем проверить существование, считаем доступным
                        count += 1
            except:
                # Игнорируем ошибки
                pass
    
    return count

@register.filter
def downloadable_count(documents):
    """Подсчитывает количество документов, доступных для скачивания"""
    if not documents:
        return 0
    
    count = 0
    for doc in documents:
        if doc.file:
            try:
                # Проверяем, есть ли файл и можно ли его скачать
                if hasattr(doc.file, 'url') and doc.file.url:
                    # Дополнительная проверка - файл должен существовать
                    if hasattr(doc.file, 'storage') and hasattr(doc.file.storage, 'exists'):
                        if doc.file.storage.exists(doc.file.name):
                            count += 1
                    else:
                        # Если не можем проверить существование, считаем доступным
                        count += 1
            except:
                # Игнорируем ошибки
                pass
    
    return count

