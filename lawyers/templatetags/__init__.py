# Пустой файл для обозначения пакета templatetags

# Принудительная загрузка тегов
try:
    from . import contract_filters
except ImportError:
    pass
