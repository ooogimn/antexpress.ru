from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import MaterialRequest
import logging

logger = logging.getLogger(__name__)

@receiver(post_save, sender=MaterialRequest)
def create_supply_request_on_material_request(sender, instance, created, **kwargs):
    """
    Автоматически создает заявку на поставку при создании заявки на материалы
    """
    if created:
        try:
            # Создаем заявку на поставку
            supply_request = instance.create_supply_request()
            if supply_request:
                logger.info(f"Автоматически создана заявка на поставку {supply_request.number} "
                           f"для заявки на материалы {instance.id}")
            else:
                logger.warning(f"Не удалось создать заявку на поставку для заявки на материалы {instance.id}")
        except Exception as e:
            logger.error(f"Ошибка при автоматическом создании заявки на поставку: {e}")

@receiver(post_save, sender=MaterialRequest)
def update_supply_request_on_material_request_update(sender, instance, created, **kwargs):
    """
    Обновляет заявку на поставку при изменении заявки на материалы
    """
    if not created and instance.supply_request:
        try:
            # Обновляем позицию в заявке на поставку
            supply_item = instance.supply_request.items.filter(tmc=instance.material).first()
            if supply_item:
                supply_item.quantity = instance.quantity
                supply_item.notes = f"Обновлено из заявки на материалы: {instance.notes or ''}"
                supply_item.save()
                logger.info(f"Обновлена позиция в заявке на поставку {instance.supply_request.number} "
                           f"для заявки на материалы {instance.id}")
        except Exception as e:
            logger.error(f"Ошибка при обновлении заявки на поставку: {e}")
