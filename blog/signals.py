from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Post, Comment, Like


@receiver(post_save, sender=Comment)
def update_post_comments_count(sender, instance, created, **kwargs):
    """Обновляет счетчик комментариев поста при создании/обновлении комментария"""
    if instance.post:
        instance.post.comments_count = instance.post.comments.filter(is_approved=True).count()
        instance.post.save(update_fields=['comments_count'])


@receiver(post_delete, sender=Comment)
def update_post_comments_count_on_delete(sender, instance, **kwargs):
    """Обновляет счетчик комментариев поста при удалении комментария"""
    if instance.post:
        instance.post.comments_count = instance.post.comments.filter(is_approved=True).count()
        instance.post.save(update_fields=['comments_count'])


@receiver(post_save, sender=Like)
def update_post_likes_count(sender, instance, created, **kwargs):
    """Обновляет счетчик лайков поста при создании/обновлении лайка"""
    if instance.post:
        instance.post.likes_count = instance.post.likes.filter(is_liked=True).count()
        instance.post.save(update_fields=['likes_count'])


@receiver(post_delete, sender=Like)
def update_post_likes_count_on_delete(sender, instance, **kwargs):
    """Обновляет счетчик лайков поста при удалении лайка"""
    if instance.post:
        instance.post.likes_count = instance.post.likes.filter(is_liked=True).count()
        instance.post.save(update_fields=['likes_count'])


@receiver(post_save, sender=Post)
def update_post_meta(sender, instance, created, **kwargs):
    """Автоматически заполняет meta-поля, если они не указаны"""
    if created:
        if not instance.meta_title:
            instance.meta_title = instance.title
        if not instance.meta_description and instance.excerpt:
            instance.meta_description = instance.excerpt[:300]
        elif not instance.meta_description:
            # Убираем HTML-теги из контента для meta-описания
            import re
            clean_content = re.sub(r'<[^>]+>', '', instance.content)
            instance.meta_description = clean_content[:300]
        
        # Сохраняем только если что-то изменилось
        if instance.meta_title != instance.title or instance.meta_description:
            instance.save(update_fields=['meta_title', 'meta_description'])

