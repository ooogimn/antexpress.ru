from django.apps import AppConfig


class ProductionConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'production'
    verbose_name ="Строительство"
    
    def ready(self):
        """Импортируем сигналы при запуске приложения"""
        import production.signals
    
