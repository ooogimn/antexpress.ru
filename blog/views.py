from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.http import JsonResponse, HttpResponseRedirect
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db.models import Q, Count, Avg
from django.core.paginator import Paginator
from django.utils import timezone
from django.contrib.auth import get_user_model

User = get_user_model()
from django.db import transaction
import json

from .models import (
    Post, Comment, Review, Message, Newsletter,
    Category, Tag, Like, SiteSettings
)
from .forms import (
    PostForm, CommentForm, GuestCommentForm, ReviewForm, GuestReviewForm,
    MessageForm, NewsletterForm, PostSearchForm, ContactForm
)


class PostListView(ListView):
    """Список всех постов"""
    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'
    paginate_by = 10
    
    def get_queryset(self):
        queryset = Post.objects.filter(status='published').exclude(slug='').exclude(slug__isnull=True).select_related(
            'author', 'category', 'smr_project'
        ).prefetch_related('tags')
        
        # Поиск
        search_form = PostSearchForm(self.request.GET)
        if search_form.is_valid():
            query = search_form.cleaned_data.get('query')
            category = search_form.cleaned_data.get('category')
            post_type = search_form.cleaned_data.get('post_type')
            date_from = search_form.cleaned_data.get('date_from')
            date_to = search_form.cleaned_data.get('date_to')
            
            if query:
                queryset = queryset.filter(
                    Q(title__icontains=query) |
                    Q(content__icontains=query) |
                    Q(excerpt__icontains=query)
                )
            
            if category:
                queryset = queryset.filter(category=category)
            
            if post_type:
                queryset = queryset.filter(post_type=post_type)
            
            if date_from:
                queryset = queryset.filter(published_at__gte=date_from)
            
            if date_to:
                queryset = queryset.filter(published_at__lte=date_to)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = PostSearchForm(self.request.GET)
        context['categories'] = Category.objects.annotate(
            post_count=Count('post', filter=Q(post__status='published'))
        )
        context['tags'] = Tag.objects.annotate(
            post_count=Count('post', filter=Q(post__status='published'))
        )
        context['recent_posts'] = Post.objects.filter(status='published').exclude(slug='').exclude(slug__isnull=True)[:5]
        return context


class PostDetailView(DetailView):
    """Детальный просмотр поста"""
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'
    
    def get_object(self):
        obj = get_object_or_404(Post, slug=self.kwargs['slug'])
        # Увеличиваем счетчик просмотров
        obj.views_count += 1
        obj.save(update_fields=['views_count'])
        return obj
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        post = self.get_object()
        
        # Комментарии
        comments = post.comments.filter(is_approved=True, parent=None).order_by('created_at')
        context['comments'] = comments
        
        # Формы
        if self.request.user.is_authenticated:
            context['comment_form'] = CommentForm()
        else:
            context['comment_form'] = GuestCommentForm()
        
        # Похожие посты
        context['related_posts'] = Post.objects.filter(
            status='published',
            category=post.category
        ).exclude(id=post.id)[:3]
        
        # Статистика лайков
        context['likes_count'] = post.get_likes_count()
        context['is_liked'] = False
        if self.request.user.is_authenticated:
            context['is_liked'] = post.likes.filter(user=self.request.user, is_liked=True).exists()
        
        return context


class CategoryPostListView(ListView):
    """Посты по категории"""
    model = Post
    template_name = 'blog/category_posts.html'
    context_object_name = 'posts'
    paginate_by = 10
    
    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'])
        return Post.objects.filter(
            category=self.category,
            status='published'
        ).select_related('author', 'smr_project').prefetch_related('tags')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        return context


class TagPostListView(ListView):
    """Посты по тегу"""
    model = Post
    template_name = 'blog/tag_posts.html'
    context_object_name = 'posts'
    paginate_by = 10
    
    def get_queryset(self):
        self.tag = get_object_or_404(Tag, slug=self.kwargs['slug'])
        return Post.objects.filter(
            tags=self.tag,
            status='published'
        ).select_related('author', 'category', 'smr_project')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tag'] = self.tag
        return context


class PostCreateView(LoginRequiredMixin, CreateView):
    """Создание нового поста"""
    model = Post
    form_class = PostForm
    template_name = 'blog/post_form.html'
    success_url = reverse_lazy('blog:post_list')
    
    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, 'Пост успешно создан!')
        return super().form_valid(form)


class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Редактирование поста"""
    model = Post
    form_class = PostForm
    template_name = 'blog/post_form.html'
    
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author or self.request.user.is_staff
    
    def form_valid(self, form):
        messages.success(self.request, 'Пост успешно обновлен!')
        return super().form_valid(form)


class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Удаление поста"""
    model = Post
    template_name = 'blog/post_confirm_delete.html'
    success_url = reverse_lazy('blog:post_list')
    
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author or self.request.user.is_staff


@require_POST
def add_comment(request, post_slug):
    """Добавление комментария"""
    post = get_object_or_404(Post, slug=post_slug)
    
    if request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.is_guest = False
            
            # Автоматическое одобрение для зарегистрированных пользователей
            comment.is_approved = True
            
            comment.save()
            messages.success(request, 'Комментарий добавлен!')
        else:
            messages.error(request, 'Ошибка в форме комментария.')
    else:
        form = GuestCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.is_guest = True
            
            # Проверяем настройки модерации
            try:
                settings = SiteSettings.objects.first()
                comment.is_approved = not settings.moderate_comments if settings else True
            except:
                comment.is_approved = True
            
            comment.save()
            
            if comment.is_approved:
                messages.success(request, 'Комментарий добавлен!')
            else:
                messages.success(request, 'Комментарий отправлен на модерацию!')
        else:
            messages.error(request, 'Ошибка в форме комментария.')
    
    return redirect('blog:post_detail', slug=post_slug)


@require_POST
def add_review(request, smr_id):
    """Добавление отзыва о проекте СМР"""
    from production.models import СМР
    smr_project = get_object_or_404(СМР, id=smr_id)
    
    if request.user.is_authenticated:
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.smr_project = smr_project
            review.author = request.user
            review.is_guest = False
            review.is_approved = True
            review.save()
            messages.success(request, 'Отзыв добавлен!')
        else:
            messages.error(request, 'Ошибка в форме отзыва.')
    else:
        form = GuestReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.smr_project = smr_project
            review.is_guest = True
            
            try:
                settings = SiteSettings.objects.first()
                review.is_approved = not settings.moderate_comments if settings else True
            except:
                review.is_approved = True
            
            review.save()
            
            if review.is_approved:
                messages.success(request, 'Отзыв добавлен!')
            else:
                messages.success(request, 'Отзыв отправлен на модерацию!')
        else:
            messages.error(request, 'Ошибка в форме отзыва.')
    
    return redirect('blog:smr_detail', smr_id=smr_id)


@require_POST
def toggle_like(request, post_id):
    """Переключение лайка"""
    post = get_object_or_404(Post, id=post_id)
    
    if request.user.is_authenticated:
        like, created = Like.objects.get_or_create(
            post=post,
            user=request.user,
            defaults={'is_liked': True}
        )
        
        if not created:
            like.is_liked = not like.is_liked
            like.save()
        
        return JsonResponse({
            'liked': like.is_liked,
            'likes_count': post.get_likes_count()
        })
    else:
        # Для гостей используем IP
        guest_ip = request.META.get('REMOTE_ADDR')
        if guest_ip:
            like, created = Like.objects.get_or_create(
                post=post,
                guest_ip=guest_ip,
                defaults={'is_liked': True, 'is_guest': True}
            )
            
            if not created:
                like.is_liked = not like.is_liked
                like.save()
            
            return JsonResponse({
                'liked': like.is_liked,
                'likes_count': post.get_likes_count()
            })
    
    return JsonResponse({'error': 'Unauthorized'}, status=401)


@login_required
def send_message(request):
    """Отправка личного сообщения"""
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = request.user
            message.save()
            messages.success(request, 'Сообщение отправлено!')
            return redirect('blog:inbox')
    else:
        form = MessageForm()
    
    return render(request, 'blog/send_message.html', {'form': form})


@login_required
def inbox(request):
    """Входящие сообщения"""
    messages_list = Message.objects.filter(
        recipient=request.user,
        is_deleted_by_recipient=False
    ).order_by('-created_at')
    
    return render(request, 'blog/inbox.html', {'messages': messages_list})


@login_required
def sent_messages(request):
    """Отправленные сообщения"""
    messages_list = Message.objects.filter(
        sender=request.user,
        is_deleted_by_recipient=False
    ).order_by('-created_at')
    
    return render(request, 'blog/sent_messages.html', {'messages': messages_list})


@login_required
def message_detail(request, message_id):
    """Просмотр сообщения"""
    message = get_object_or_404(Message, id=message_id)
    
    # Отмечаем как прочитанное
    if message.recipient == request.user and not message.is_read:
        message.is_read = True
        message.read_at = timezone.now()
        message.save(update_fields=['is_read', 'read_at'])
    
    return render(request, 'blog/message_detail.html', {'message': message})


@require_POST
def delete_message(request, message_id):
    """Удаление сообщения"""
    message = get_object_or_404(Message, id=message_id)
    
    if request.user == message.sender:
        message.is_deleted_by_sender = True
        message.save(update_fields=['is_deleted_by_sender'])
    elif request.user == message.recipient:
        message.is_deleted_by_recipient = True
        message.save(update_fields=['is_deleted_by_recipient'])
    
    messages.success(request, 'Сообщение удалено!')
    return redirect('blog:inbox')


@require_POST
def subscribe_newsletter(request):
    """Подписка на новости"""
    form = NewsletterForm(request.POST)
    if form.is_valid():
        email = form.cleaned_data['email']
        newsletter, created = Newsletter.objects.get_or_create(
            email=email,
            defaults={'is_active': True}
        )
        
        if created:
            messages.success(request, 'Вы успешно подписались на новости!')
        else:
            if newsletter.is_active:
                messages.info(request, 'Вы уже подписаны на новости.')
            else:
                newsletter.is_active = True
                newsletter.unsubscribed_at = None
                newsletter.save()
                messages.success(request, 'Подписка восстановлена!')
    else:
        messages.error(request, 'Неверный email адрес.')
    
    return redirect('blog:post_list')


@require_POST
def unsubscribe_newsletter(request, email):
    """Отписка от новостей"""
    try:
        newsletter = Newsletter.objects.get(email=email)
        newsletter.is_active = False
        newsletter.unsubscribed_at = timezone.now()
        newsletter.save()
        messages.success(request, 'Вы отписались от новостей.')
    except Newsletter.DoesNotExist:
        messages.error(request, 'Email не найден в списке подписчиков.')
    
    return redirect('blog:post_list')


def contact(request):
    """Форма обратной связи"""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            # Здесь можно добавить логику отправки email
            messages.success(request, 'Сообщение отправлено! Мы свяжемся с вами в ближайшее время.')
            return redirect('blog:contact')
    else:
        form = ContactForm()
    
    return render(request, 'blog/contact.html', {'form': form})


def smr_projects(request):
    """Список проектов СМР с прогрессом"""
    from production.models import СМР
    
    projects = СМР.objects.all().prefetch_related('progress', 'reviews')
    
    # Добавляем статистику
    for project in projects:
        try:
            progress = project.progress
        except:
            progress = None
        
        # Средняя оценка
        avg_rating = project.reviews.filter(is_approved=True).aggregate(
            avg_rating=Avg('rating')
        )['avg_rating'] or 0
        
        project.avg_rating = round(avg_rating, 1)
        project.progress_obj = progress
    
    return render(request, 'blog/smr_projects.html', {'projects': projects})


def smr_detail(request, smr_id):
    """Детальная информация о проекте СМР"""
    from production.models import СМР
    
    smr_project = get_object_or_404(СМР, id=smr_id)
    
    try:
        progress = smr_project.progress
    except:
        progress = None
    
    reviews = smr_project.reviews.filter(is_approved=True).order_by('-created_at')
    
    # Формы для отзывов
    if request.user.is_authenticated:
        review_form = ReviewForm()
    else:
        review_form = GuestReviewForm()
    
    context = {
        'smr_project': smr_project,
        'progress': progress,
        'reviews': reviews,
        'review_form': review_form,
    }
    
    return render(request, 'blog/smr_detail.html', context)


@login_required
def update_project_progress(request, smr_id):
    """Обновление прогресса проекта"""
    from production.models import СМР, ProjectProgress
    
    smr_project = get_object_or_404(СМР, id=smr_id)
    
    if request.method == 'POST':
        # Создаем простую форму для обновления прогресса
        completion_percentage = request.POST.get('completion_percentage')
        current_stage = request.POST.get('current_stage')
        description = request.POST.get('description')
        
        if completion_percentage and current_stage:
            progress, created = ProjectProgress.objects.get_or_create(
                smr_project=smr_project,
                defaults={
                    'completion_percentage': completion_percentage,
                    'current_stage': current_stage,
                    'description': description or ''
                }
            )
            
            if not created:
                progress.completion_percentage = completion_percentage
                progress.current_stage = current_stage
                progress.description = description or ''
                progress.save()
            
            messages.success(request, 'Прогресс проекта обновлен!')
            return redirect('blog:smr_detail', smr_id=smr_id)
    else:
        try:
            progress = smr_project.progress
        except:
            progress = None
    
    return render(request, 'blog/update_progress.html', {
        'progress': progress,
        'smr_project': smr_project
    })


def blog_dashboard(request):
    """Дашборд блога"""
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещен.')
        return redirect('blog:post_list')
    
    # Статистика
    total_posts = Post.objects.count()
    published_posts = Post.objects.filter(status='published').count()
    draft_posts = Post.objects.filter(status='draft').count()
    
    total_comments = Comment.objects.count()
    pending_comments = Comment.objects.filter(is_approved=False).count()
    
    total_reviews = Review.objects.count()
    pending_reviews = Review.objects.filter(is_approved=False).count()
    
    total_messages = Message.objects.count()
    unread_messages = Message.objects.filter(is_read=False).count()
    
    # Последние посты (исключаем посты с пустыми slug'ами)
    recent_posts = Post.objects.exclude(slug='').exclude(slug__isnull=True).order_by('-created_at')[:5]
    
    # Последние комментарии
    recent_comments = Comment.objects.order_by('-created_at')[:5]
    
    # Категории для сайдбара
    categories = Category.objects.annotate(posts_count=Count('post'))
    
    context = {
        'total_posts': total_posts,
        'published_posts': published_posts,
        'draft_posts': draft_posts,
        'total_comments': total_comments,
        'pending_comments': pending_comments,
        'total_reviews': total_reviews,
        'pending_reviews': pending_reviews,
        'total_messages': total_messages,
        'unread_messages': unread_messages,
        'recent_posts': recent_posts,
        'recent_comments': recent_comments,
        'categories': categories,
    }
    
    return render(request, 'blog/dashboard.html', context)


def vacancies(request):
    """Список вакансий"""
    vacancies = Post.objects.filter(
        post_type='vacancy',
        status='published'
    ).exclude(slug='').exclude(slug__isnull=True).order_by('-published_at')
    
    return render(request, 'blog/vacancies.html', {'vacancies': vacancies})


def news(request):
    """Список новостей"""
    news_list = Post.objects.filter(
        post_type='news',
        status='published'
    ).exclude(slug='').exclude(slug__isnull=True).order_by('-published_at')
    
    return render(request, 'blog/news.html', {'news_list': news_list})


def achievements(request):
    """Список достижений"""
    achievements = Post.objects.filter(
        post_type='achievement',
        status='published'
    ).exclude(slug='').exclude(slug__isnull=True).order_by('-published_at')
    
    return render(request, 'blog/achievements.html', {'achievements': achievements})
