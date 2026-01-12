from django.contrib import admin
from .models import (
    Category, Tag, Post, PostImage, Comment, Like, 
    Review, Message, Newsletter, SiteSettings
)

# Register your models here.

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'color', 'created_at']
    list_editable = ['color']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'color']
    list_editable = ['color']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'post_type', 'status', 'views_count', 'created_at']
    list_filter = ['status', 'post_type', 'category', 'created_at', 'published_at']
    search_fields = ['title', 'content', 'excerpt']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'slug', 'content', 'excerpt', 'author', 'category', 'tags')
        }),
        ('Тип и статус', {
            'fields': ('post_type', 'status', 'published_at')
        }),
        ('Связи', {
            'fields': ('smr_project',),
            'classes': ('collapse',)
        }),
        ('Медиа', {
            'fields': ('featured_image', 'video_url'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

@admin.register(PostImage)
class PostImageAdmin(admin.ModelAdmin):
    list_display = ['post', 'caption', 'order', 'created_at']
    list_filter = ['post', 'created_at']
    search_fields = ['post__title', 'caption']
    ordering = ['post', 'order']

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['post', 'get_author_name', 'is_approved', 'is_guest', 'created_at']
    list_filter = ['is_approved', 'is_guest', 'created_at']
    search_fields = ['post__title', 'content', 'guest_name', 'author__username']
    ordering = ['-created_at']
    actions = ['approve_comments', 'disapprove_comments']
    
    def get_author_name(self, obj):
        return obj.get_author_name()
    get_author_name.short_description = 'Автор'
    
    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True)
    approve_comments.short_description = "Одобрить выбранные комментарии"
    
    def disapprove_comments(self, request, queryset):
        queryset.update(is_approved=False)
    disapprove_comments.short_description = "Отклонить выбранные комментарии"

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['post', 'get_user_info', 'is_liked', 'is_guest', 'created_at']
    list_filter = ['is_liked', 'is_guest', 'created_at']
    search_fields = ['post__title', 'user__username', 'guest_ip']
    ordering = ['-created_at']
    
    def get_user_info(self, obj):
        if obj.user:
            return obj.user.username
        return f"IP: {obj.guest_ip}"
    get_user_info.short_description = 'Пользователь'

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['smr_project', 'get_author_name', 'rating', 'title', 'is_approved', 'is_guest', 'created_at']
    list_filter = ['rating', 'is_approved', 'is_guest', 'created_at']
    search_fields = ['smr_project__name', 'title', 'content', 'guest_name', 'author__username']
    ordering = ['-created_at']
    actions = ['approve_reviews', 'disapprove_reviews']
    
    def get_author_name(self, obj):
        return obj.get_author_name()
    get_author_name.short_description = 'Автор'
    
    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)
    approve_reviews.short_description = "Одобрить выбранные отзывы"
    
    def disapprove_reviews(self, request, queryset):
        queryset.update(is_approved=False)
    disapprove_reviews.short_description = "Отклонить выбранные отзывы"

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['subject', 'sender', 'recipient', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['subject', 'content', 'sender__username', 'recipient__username']
    ordering = ['-created_at']
    readonly_fields = ['created_at']

@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ['email', 'is_active', 'subscribed_at', 'unsubscribed_at']
    list_filter = ['is_active', 'subscribed_at', 'unsubscribed_at']
    search_fields = ['email']
    ordering = ['-subscribed_at']
    readonly_fields = ['subscribed_at', 'unsubscribed_at']
    actions = ['activate_subscriptions', 'deactivate_subscriptions']
    
    def activate_subscriptions(self, request, queryset):
        queryset.update(is_active=True, unsubscribed_at=None)
    activate_subscriptions.short_description = "Активировать выбранные подписки"
    
    def deactivate_subscriptions(self, request, queryset):
        from django.utils import timezone
        queryset.update(is_active=False, unsubscribed_at=timezone.now())
    deactivate_subscriptions.short_description = "Деактивировать выбранные подписки"

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ['site_name', 'posts_per_page', 'allow_guest_comments', 'moderate_comments', 'updated_at']
    list_editable = ['posts_per_page', 'allow_guest_comments', 'moderate_comments']
    readonly_fields = ['updated_at']
    
    def has_add_permission(self, request):
        # Разрешаем создание только одного экземпляра
        return not SiteSettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        # Запрещаем удаление настроек сайта
        return False
