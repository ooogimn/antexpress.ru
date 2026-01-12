from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import СМР, ProjectMedia
from .forms import ProjectMediaForm
from blog.models import Post


def landing_projects(request):
    """Представление для отображения проектов на лендинге"""
    # Получаем активные проекты с медиафайлами
    all_projects = СМР.objects.filter(
        status__in=['in_progress', 'completed']
    ).prefetch_related('media_files').order_by('-start_date')
    
    # Группируем проекты по статусу
    active_projects = all_projects.filter(status='in_progress')[:6]
    completed_projects = all_projects.filter(status='completed')[:6]
    
    # Получаем главные изображения для каждого проекта
    for project in list(active_projects) + list(completed_projects):
        featured_media = project.media_files.filter(is_featured=True, media_type='photo').first()
        if featured_media:
            project.featured_image = featured_media
        else:
            project.featured_image = None
    
    # Получаем 4 последних опубликованных поста из блога
    try:
        latest_posts = Post.objects.filter(
            status='published'
        ).select_related('author', 'category').prefetch_related('tags')[:4]
    except Exception:
        # Если возникла ошибка при получении постов, устанавливаем пустой список
        latest_posts = []
    
    context = {
        'active_projects': active_projects,
        'completed_projects': completed_projects,
        'all_projects': all_projects[:12],
        'latest_posts': latest_posts,
    }
    return render(request, 'production/landing_projects.html', context)


def project_gallery(request, project_id):
    """Галерея проекта СМР"""
    project = get_object_or_404(СМР, pk=project_id)
    media_files = project.media_files.all().order_by('order', '-created_at')
    
    # Разделяем на фото и видео
    photos = media_files.filter(media_type='photo')
    videos = media_files.filter(media_type='video')
    
    context = {
        'project': project,
        'photos': photos,
        'videos': videos,
        'media_files': media_files,
    }
    return render(request, 'production/project_gallery.html', context)


@login_required
def project_media_upload(request, project_id):
    """Загрузка медиафайлов к проекту"""
    project = get_object_or_404(СМР, pk=project_id)
    
    if request.method == 'POST':
        form = ProjectMediaForm(request.POST, request.FILES, project=project)
        if form.is_valid():
            media = form.save(commit=False)
            media.project = project
            media.created_by = request.user
            media.save()
            
            messages.success(request, 'Медиафайл успешно загружен')
            return redirect('production:project_gallery', project_id=project_id)
    else:
        form = ProjectMediaForm(project=project)
    
    context = {
        'form': form,
        'project': project,
        'title': f'Загрузка медиафайлов: {project.name}'
    }
    return render(request, 'production/project_media_upload.html', context)


@login_required
def project_media_delete(request, media_id):
    """Удаление медиафайла проекта"""
    media = get_object_or_404(ProjectMedia, pk=media_id)
    project_id = media.project.id
    
    if request.method == 'POST':
        media_name = media.title or media.file.name
        media.delete()
        messages.success(request, f'Медиафайл "{media_name}" успешно удален')
        return redirect('production:project_gallery', project_id=project_id)
    
    context = {
        'media': media,
        'project': media.project,
        'title': f'Удаление медиафайла: {media.title or media.file.name}'
    }
    return render(request, 'production/project_media_confirm_delete.html', context)


@login_required
def project_media_edit(request, media_id):
    """Редактирование медиафайла проекта"""
    media = get_object_or_404(ProjectMedia, pk=media_id)
    
    if request.method == 'POST':
        form = ProjectMediaForm(request.POST, request.FILES, instance=media, project=media.project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Медиафайл успешно обновлен')
            return redirect('production:project_gallery', project_id=media.project.id)
    else:
        form = ProjectMediaForm(instance=media, project=media.project)
    
    context = {
        'form': form,
        'media': media,
        'project': media.project,
        'title': f'Редактирование медиафайла: {media.title or media.file.name}'
    }
    return render(request, 'production/project_media_edit.html', context)

