from django.urls import path
from . import views

app_name = 'blog'

urlpatterns = [
    # Основные страницы блога
    path('', views.PostListView.as_view(), name='post_list'),
    path('category/<str:slug>/', views.CategoryPostListView.as_view(), name='category_posts'),
    path('tag/<str:slug>/', views.TagPostListView.as_view(), name='tag_posts'),
    
    # Создание и редактирование постов (ВАЖНО: размещаем ПЕРЕД детальным просмотром)
    path('post/new/', views.PostCreateView.as_view(), name='post_create'),
    path('post/<str:slug>/edit/', views.PostUpdateView.as_view(), name='post_edit'),
    path('post/<str:slug>/delete/', views.PostDeleteView.as_view(), name='post_delete'),
    
    # Комментарии и лайки
    path('post/<str:slug>/comment/', views.add_comment, name='add_comment'),
    
    # Детальный просмотр поста (размещаем ПОСЛЕ всех остальных post/ путей)
    path('post/<str:slug>/', views.PostDetailView.as_view(), name='post_detail'),
    path('post/<int:post_id>/like/', views.toggle_like, name='toggle_like'),
    
    # Отзывы о проектах СМР
    path('smr/<int:smr_id>/review/', views.add_review, name='add_review'),
    
    # Личные сообщения
    path('messages/send/', views.send_message, name='send_message'),
    path('messages/inbox/', views.inbox, name='inbox'),
    path('messages/sent/', views.sent_messages, name='sent_messages'),
    path('messages/<int:message_id>/', views.message_detail, name='message_detail'),
    path('messages/<int:message_id>/delete/', views.delete_message, name='delete_message'),
    
    # Подписка на новости
    path('newsletter/subscribe/', views.subscribe_newsletter, name='subscribe_newsletter'),
    path('newsletter/unsubscribe/<str:email>/', views.unsubscribe_newsletter, name='unsubscribe_newsletter'),
    
    # Обратная связь
    path('contact/', views.contact, name='contact'),
    
    # Проекты СМР
    path('smr/', views.smr_projects, name='smr_projects'),
    path('smr/<int:smr_id>/', views.smr_detail, name='smr_detail'),
    path('smr/<int:smr_id>/progress/', views.update_project_progress, name='update_progress'),
    
    # Специальные разделы
    path('vacancies/', views.vacancies, name='vacancies'),
    path('news/', views.news, name='news'),
    path('achievements/', views.achievements, name='achievements'),
    
    # Административная панель
    path('dashboard/', views.blog_dashboard, name='dashboard'),
]
