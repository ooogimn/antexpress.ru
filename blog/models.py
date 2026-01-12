from django.db import models
from django.conf import settings
from django.urls import reverse
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator
from production.models import СМР
from ckeditor.fields import RichTextField
import uuid

"""Категории для постов"""
class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название")
    slug = models.SlugField(unique=True, verbose_name="URL")
    description = models.TextField(blank=True, verbose_name="Описание")
    icon = models.CharField(max_length=50, blank=True, verbose_name="Иконка")
    color = models.CharField(max_length=7, default="#007bff", verbose_name="Цвет")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

"""Теги для постов"""
class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Название")
    slug = models.SlugField(unique=True, verbose_name="URL")
    color = models.CharField(max_length=7, default="#6c757d", verbose_name="Цвет")
    
    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

"""Посты блога"""
class Post(models.Model):
    POST_TYPES = [
        ('article', 'Статья'),
        ('news', 'Новость'),
        ('project_update', 'Обновление проекта'),
        ('vacancy', 'Вакансия'),
        ('achievement', 'Достижение'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('published', 'Опубликовано'),
        ('archived', 'Архив'),
    ]
    
    title = models.CharField(max_length=200, verbose_name="Заголовок")
    slug = models.SlugField(unique=True, verbose_name="URL")
    content = RichTextField(verbose_name="Содержание")
    excerpt = models.TextField(max_length=500, blank=True, verbose_name="Краткое описание")
    
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Автор")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Категория")
    tags = models.ManyToManyField(Tag, blank=True, verbose_name="Теги")
    
    post_type = models.CharField(max_length=20, choices=POST_TYPES, default='article', verbose_name="Тип поста")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft', verbose_name="Статус")
    
    # Связь с проектом СМР (опционально)
    smr_project = models.ForeignKey(СМР, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Проект СМР")
    
    # Медиа
    featured_image = models.ImageField(upload_to='blog/featured/', blank=True, verbose_name="Главное изображение")
    video_url = models.URLField(blank=True, verbose_name="URL видео")
    
    # Статистика
    views_count = models.PositiveIntegerField(default=0, verbose_name="Количество просмотров")
    likes_count = models.PositiveIntegerField(default=0, verbose_name="Количество лайков")
    comments_count = models.PositiveIntegerField(default=0, verbose_name="Количество комментариев")
    
    # Метаданные
    meta_title = models.CharField(max_length=200, blank=True, verbose_name="Meta заголовок")
    meta_description = models.TextField(max_length=300, blank=True, verbose_name="Meta описание")
    
    # Временные метки
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    published_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата публикации")
    
    class Meta:
        verbose_name = "Пост"
        verbose_name_plural = "Посты"
        ordering = ['-published_at', '-created_at']
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if self.status == 'published' and not self.published_at:
            from django.utils import timezone
            self.published_at = timezone.now()
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('blog:post_detail', kwargs={'slug': self.slug})
    
    def get_likes_count(self):
        return self.likes.filter(is_liked=True).count()
    
    def get_comments_count(self):
        return self.comments.filter(is_approved=True).count()

"""Изображения для постов"""
class PostImage(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='images', verbose_name="Пост")
    image = models.ImageField(upload_to='blog/posts/', verbose_name="Изображение")
    caption = models.CharField(max_length=200, blank=True, verbose_name="Подпись")
    order = models.PositiveIntegerField(default=0, verbose_name="Порядок")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    class Meta:
        verbose_name = "Изображение поста"
        verbose_name_plural = "Изображения постов"
        ordering = ['order', 'created_at']
    
    def __str__(self):
        return f"Изображение для {self.post.title}"

"""Комментарии к постам"""
class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name="Пост")
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies', verbose_name="Родительский комментарий")
    
    # Для незарегистрированных пользователей
    guest_name = models.CharField(max_length=100, blank=True, verbose_name="Имя гостя")
    guest_email = models.EmailField(blank=True, verbose_name="Email гостя")
    
    # Для зарегистрированных пользователей
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Автор")
    
    content = models.TextField(verbose_name="Содержание")
    is_approved = models.BooleanField(default=False, verbose_name="Одобрен")
    is_guest = models.BooleanField(default=False, verbose_name="Гостевой комментарий")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    class Meta:
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"
        ordering = ['created_at']
    
    def __str__(self):
        if self.author:
            return f"Комментарий от {self.author.username}"
        return f"Комментарий от {self.guest_name}"
    
    def get_author_name(self):
        if self.author:
            return self.author.get_full_name() or self.author.username
        return self.guest_name

"""Лайки для постов"""
class Like(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes', verbose_name="Пост")
    
    # Для незарегистрированных пользователей
    guest_ip = models.GenericIPAddressField(null=True, blank=True, verbose_name="IP гостя")
    guest_user_agent = models.TextField(blank=True, verbose_name="User-Agent гостя")
    
    # Для зарегистрированных пользователей
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Пользователь")
    
    is_liked = models.BooleanField(default=True, verbose_name="Лайк")
    is_guest = models.BooleanField(default=False, verbose_name="Гостевой лайк")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    class Meta:
        verbose_name = "Лайк"
        verbose_name_plural = "Лайки"
        unique_together = [['post', 'user'], ['post', 'guest_ip']]
    
    def __str__(self):
        if self.user:
            return f"Лайк от {self.user.username}"
        return f"Лайк от IP {self.guest_ip}"

"""Отзывы о проектах СМР"""
class Review(models.Model):
    smr_project = models.ForeignKey(СМР, on_delete=models.CASCADE, related_name='reviews', verbose_name="Проект СМР")
    
    # Для незарегистрированных пользователей
    guest_name = models.CharField(max_length=100, blank=True, verbose_name="Имя гостя")
    guest_email = models.EmailField(blank=True, verbose_name="Email гостя")
    
    # Для зарегистрированных пользователей
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Автор")
    
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="Оценка"
    )
    title = models.CharField(max_length=200, verbose_name="Заголовок отзыва")
    content = models.TextField(verbose_name="Содержание отзыва")
    
    is_approved = models.BooleanField(default=False, verbose_name="Одобрен")
    is_guest = models.BooleanField(default=False, verbose_name="Гостевой отзыв")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ['-created_at']
    
    def __str__(self):
        if self.author:
            return f"Отзыв от {self.author.username} на {self.smr_project}"
        return f"Отзыв от {self.guest_name} на {self.smr_project}"

"""Личные сообщения между пользователями"""
class Message(models.Model):
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages', verbose_name="Отправитель")
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_messages', verbose_name="Получатель")
    
    subject = models.CharField(max_length=200, verbose_name="Тема")
    content = models.TextField(verbose_name="Содержание")
    
    is_read = models.BooleanField(default=False, verbose_name="Прочитано")
    is_deleted_by_sender = models.BooleanField(default=False, verbose_name="Удалено отправителем")
    is_deleted_by_recipient = models.BooleanField(default=False, verbose_name="Удалено получателем")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата отправки")
    read_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата прочтения")
    
    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Сообщение от {self.sender} к {self.recipient}: {self.subject}"

"""Подписка на новости"""
class Newsletter(models.Model):
    email = models.EmailField(unique=True, verbose_name="Email")
    is_active = models.BooleanField(default=True, verbose_name="Активна")
    subscribed_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата подписки")
    unsubscribed_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата отписки")
    
    class Meta:
        verbose_name = "Подписка на новости"
        verbose_name_plural = "Подписки на новости"
        ordering = ['-subscribed_at']
    
    def __str__(self):
        return self.email

"""Настройки сайта"""
class SiteSettings(models.Model):
    site_name = models.CharField(max_length=100, default="ANTEXPRESS", verbose_name="Название сайта")
    site_description = models.TextField(blank=True, verbose_name="Описание сайта")
    
    # Настройки блога
    posts_per_page = models.PositiveIntegerField(default=10, verbose_name="Постов на странице")
    allow_guest_comments = models.BooleanField(default=True, verbose_name="Разрешить гостевые комментарии")
    moderate_comments = models.BooleanField(default=True, verbose_name="Модерация комментариев")
    
    # Настройки уведомлений
    email_notifications = models.BooleanField(default=True, verbose_name="Email уведомления")
    
    # Мета-теги
    meta_keywords = models.TextField(blank=True, verbose_name="Meta ключевые слова")
    meta_description = models.TextField(blank=True, verbose_name="Meta описание")
    
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    class Meta:
        verbose_name = "Настройка сайта"
        verbose_name_plural = "Настройки сайта"
    
    def __str__(self):
        return "Настройки сайта"
    
    def save(self, *args, **kwargs):
        # Ограничиваем до одного экземпляра
        if not self.pk and SiteSettings.objects.exists():
            return
        super().save(*args, **kwargs)
