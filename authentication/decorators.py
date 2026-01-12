from django.shortcuts import redirect
from django.contrib import messages
from django.http import HttpResponseForbidden
from functools import wraps
from .models import AccessControl, DocumentAccess


def section_access_required(section, permission='view'):
    """
    Декоратор для проверки доступа к разделу
    
    Args:
        section (str): Название раздела (supply, production, participants, etc.)
        permission (str): Требуемое разрешение (view, create, edit, delete, approve, export)
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Необходима авторизация для доступа к этому разделу')
                return redirect('authentication:auth_method_choice')
            
            # Проверяем права доступа
            if not has_section_access(request.user, section, permission):
                messages.error(request, f'У вас нет прав для доступа к разделу "{section}"')
                return HttpResponseForbidden('Доступ запрещен')
            
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator


def document_access_required(document_type, permission='view'):
    """
    Декоратор для проверки доступа к документам определенного типа
    
    Args:
        document_type (str): Тип документа (contract, invoice, specification, etc.)
        permission (str): Требуемое разрешение (view, create, edit, delete, approve, download)
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Необходима авторизация для доступа к документам')
                return redirect('authentication:auth_method_choice')
            
            # Проверяем права доступа к документам
            if not has_document_access(request.user, document_type, permission):
                messages.error(request, f'У вас нет прав для работы с документами типа "{document_type}"')
                return HttpResponseForbidden('Доступ запрещен')
            
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator


def has_section_access(user, section, permission='view'):
    """
    Проверка доступа пользователя к разделу
    
    Args:
        user: Пользователь
        section (str): Название раздела
        permission (str): Требуемое разрешение
    
    Returns:
        bool: True если есть доступ, False если нет
    """
    try:
        # Получаем роль пользователя
        user_role = user.profile.role
        if not user_role:
            return False
        
        # Проверяем правило доступа
        access_control = AccessControl.objects.get(
            role=user_role,
            section=section,
            is_active=True
        )
        
        # Проверяем конкретное разрешение
        if permission == 'view':
            return access_control.can_view
        elif permission == 'create':
            return access_control.can_create
        elif permission == 'edit':
            return access_control.can_edit
        elif permission == 'delete':
            return access_control.can_delete
        elif permission == 'approve':
            return access_control.can_approve
        elif permission == 'export':
            return access_control.can_export
        
        return False
        
    except (AccessControl.DoesNotExist, AttributeError):
        return False


def has_document_access(user, document_type, permission='view'):
    """
    Проверка доступа пользователя к документам определенного типа
    
    Args:
        user: Пользователь
        document_type (str): Тип документа
        permission (str): Требуемое разрешение
    
    Returns:
        bool: True если есть доступ, False если нет
    """
    try:
        # Получаем роль пользователя
        user_role = user.profile.role
        if not user_role:
            return False
        
        # Проверяем правило доступа к документам
        document_access = DocumentAccess.objects.get(
            role=user_role,
            document_type=document_type,
            is_active=True
        )
        
        # Проверяем конкретное разрешение
        if permission == 'view':
            return document_access.can_view
        elif permission == 'create':
            return document_access.can_create
        elif permission == 'edit':
            return document_access.can_edit
        elif permission == 'delete':
            return document_access.can_delete
        elif permission == 'approve':
            return document_access.can_approve
        elif permission == 'download':
            return document_access.can_download
        
        return False
        
    except (DocumentAccess.DoesNotExist, AttributeError):
        return False


def admin_required(view_func):
    """
    Декоратор для проверки прав администратора
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Необходима авторизация')
            return redirect('authentication:auth_method_choice')
        
        if not (request.user.is_staff or request.user.is_superuser):
            messages.error(request, 'Необходимы права администратора')
            return HttpResponseForbidden('Доступ запрещен')
        
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def verified_user_required(view_func):
    """
    Декоратор для проверки верифицированного пользователя
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Необходима авторизация')
            return redirect('authentication:auth_method_choice')
        
        # Проверяем, что у пользователя есть хотя бы один подтвержденный способ аутентификации
        if not request.user.available_auth_methods:
            messages.error(request, 'Необходимо подтвердить хотя бы один способ аутентификации')
            return redirect('authentication:verification', user_id=request.user.id)
        
        return view_func(request, *args, **kwargs)
    return _wrapped_view 