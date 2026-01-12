from django.core.management.base import BaseCommand
from blog.models import Category, Tag, Post, Comment, Like, Review, Message, Newsletter, ProjectProgress, SiteSettings

class Command(BaseCommand):
    help = 'Сбрасывает и пересоздает данные блога'

    def handle(self, *args, **options):
        self.stdout.write('Сброс данных блога...')
        
        # Удаляем все данные
        Post.objects.all().delete()
        Comment.objects.all().delete()
        Like.objects.all().delete()
        Review.objects.all().delete()
        Message.objects.all().delete()
        Newsletter.objects.all().delete()
        ProjectProgress.objects.all().delete()
        Category.objects.all().delete()
        Tag.objects.all().delete()
        SiteSettings.objects.all().delete()
        
        self.stdout.write('Все данные удалены')
        
        # Запускаем setup_blog для пересоздания
        self.stdout.write('Пересоздание данных...')
        from django.core.management import call_command
        call_command('setup_blog')
        
        self.stdout.write(
            self.style.SUCCESS('Данные блога успешно сброшены и пересозданы!')
        )


