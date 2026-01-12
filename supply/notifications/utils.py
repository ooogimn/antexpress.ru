from django.contrib.contenttypes.models import ContentType
from django.utils import timezone
from .models import ActivityLog


def log_activity(event_type, title, description='', user=None, content_object=None, 
                priority='normal', metadata=None):
    """
    Создает запись в журнале событий
    
    Args:
        event_type (str): Тип события из EVENT_TYPES
        title (str): Заголовок события
        description (str): Описание события
        user: Пользователь, вызвавший событие
        content_object: Связанный объект
        priority (str): Приоритет события
        metadata (dict): Дополнительные данные
    """
    try:
        # Определяем content_type и object_id если передан content_object
        content_type = None
        object_id = None
        
        if content_object:
            content_type = ContentType.objects.get_for_model(content_object)
            object_id = content_object.id
        
        # Создаем запись в журнале
        ActivityLog.objects.create(
            event_type=event_type,
            title=title,
            description=description,
            user=user,
            content_type=content_type,
            object_id=object_id,
            priority=priority,
            metadata=metadata or {}
        )
        
        return True
    except Exception as e:
        # В продакшене здесь можно добавить логирование ошибок
        print(f"Ошибка при создании записи в журнале событий: {e}")
        return False


def log_project_activity(project, action, user=None, **kwargs):
    """Логирует действия с проектами"""
    event_mapping = {
        'created': 'project_created',
        'updated': 'project_updated',
        'completed': 'project_completed',
        'deleted': 'project_deleted',
    }
    
    event_type = event_mapping.get(action, 'other')
    title = f"Проект {action}: {project.name}"
    description = f"Проект '{project.name}' был {action}"
    
    return log_activity(
        event_type=event_type,
        title=title,
        description=description,
        user=user,
        content_object=project,
        metadata=kwargs
    )


def log_work_order_activity(work_order, action, user=None, **kwargs):
    """Логирует действия с нарядами"""
    event_mapping = {
        'created': 'work_order_created',
        'updated': 'work_order_updated',
        'completed': 'work_order_completed',
        'deleted': 'work_order_deleted',
    }
    
    event_type = event_mapping.get(action, 'other')
    title = f"Наряд {action}: {work_order.title}"
    description = f"Наряд '{work_order.title}' был {action}"
    
    return log_activity(
        event_type=event_type,
        title=title,
        description=description,
        user=user,
        content_object=work_order,
        metadata=kwargs
    )


def log_document_activity(document, action, user=None, **kwargs):
    """Логирует действия с документами"""
    event_mapping = {
        'created': 'document_created',
        'updated': 'document_updated',
        'approved': 'document_approved',
        'deleted': 'document_deleted',
    }
    
    event_type = event_mapping.get(action, 'other')
    title = f"Документ {action}: {document.number}"
    description = f"Документ '{document.number}' был {action}"
    
    return log_activity(
        event_type=event_type,
        title=title,
        description=description,
        user=user,
        content_object=document,
        metadata=kwargs
    )


def log_material_activity(material_request, action, user=None, **kwargs):
    """Логирует действия с заявками на материалы"""
    event_mapping = {
        'created': 'material_requested',
        'approved': 'material_approved',
        'delivered': 'material_delivered',
        'cancelled': 'material_cancelled',
    }
    
    event_type = event_mapping.get(action, 'other')
    title = f"Заявка на материалы {action}: {material_request.number}"
    description = f"Заявка на материалы '{material_request.number}' была {action}"
    
    return log_activity(
        event_type=event_type,
        title=title,
        description=description,
        user=user,
        content_object=material_request,
        metadata=kwargs
    )


def log_user_activity(user, action, **kwargs):
    """Логирует действия пользователей"""
    event_mapping = {
        'login': 'user_login',
        'logout': 'user_logout',
        'profile_updated': 'user_profile_updated',
        'password_changed': 'user_password_changed',
    }
    
    event_type = event_mapping.get(action, 'other')
    title = f"Пользователь {action}: {user.username}"
    description = f"Пользователь {user.username} выполнил действие: {action}"
    
    return log_activity(
        event_type=event_type,
        title=title,
        description=description,
        user=user,
        metadata=kwargs
    )


def log_system_activity(title, description, priority='normal', **kwargs):
    """Логирует системные события"""
    return log_activity(
        event_type='system_notification',
        title=title,
        description=description,
        priority=priority,
        metadata=kwargs
    )
