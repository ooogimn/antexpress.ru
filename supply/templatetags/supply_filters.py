from django import template

register = template.Library()

@register.filter
def multiply(value, arg):
    """
    Умножает значение на аргумент
    Использование: {{ value|multiply:arg }}
    """
    try:
        # Простая проверка на None
        if value is None or arg is None:
            return 0
        
        # Преобразуем в числа
        if isinstance(value, str):
            value = float(value)
        if isinstance(arg, str):
            arg = float(arg)
        
        return value * arg
    except (ValueError, TypeError):
        return 0
