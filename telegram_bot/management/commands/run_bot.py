from django.core.management.base import BaseCommand
from django.conf import settings
from telegram_bot.bot import bot


class Command(BaseCommand):
    help = 'Запуск Telegram бота для мониторинга строительного процесса'

    def add_arguments(self, parser):
        parser.add_argument(
            '--webhook',
            action='store_true',
            help='Запуск в режиме webhook вместо polling',
        )

    def handle(self, *args, **options):
        if not settings.TELEGRAM_BOT_TOKEN:
            self.stdout.write(
                self.style.ERROR('❌ TELEGRAM_BOT_TOKEN не настроен в settings.py')
            )
            self.stdout.write(
                self.style.WARNING('Добавьте TELEGRAM_BOT_TOKEN в файл .env')
            )
            return

        self.stdout.write(
            self.style.SUCCESS('🤖 Запуск Telegram бота...')
        )
        
        try:
            if options['webhook']:
                self.stdout.write('🌐 Запуск в режиме webhook')
                # Здесь можно добавить логику для webhook
                # bot.application.run_webhook(...)
            else:
                self.stdout.write('📡 Запуск в режиме polling')
                bot.run()
        except KeyboardInterrupt:
            self.stdout.write(
                self.style.WARNING('\n⏹️  Остановка бота...')
            )
            bot.stop()
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Ошибка при запуске бота: {e}')
            ) 