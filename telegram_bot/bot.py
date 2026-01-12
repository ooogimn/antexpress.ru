import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from django.conf import settings
from django.utils import timezone
from django.db.models import Q, Count, Sum, F
from datetime import datetime, timedelta

from .models import TelegramUser, BotSession, BotNotification
from production.models import (
    СМР, WorkOrder, MaterialRequest, MaterialConsumption, 
    WorkProgress
)
from supply.models import WarehouseTMC, TMC
from participants.models import Organization

logger = logging.getLogger(__name__)


class ConstructionBot:
    def __init__(self):
        self.token = settings.TELEGRAM_BOT_TOKEN
        self.application = Application.builder().token(self.token).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Настройка обработчиков команд"""
        # Команды
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("projects", self.projects_command))
        self.application.add_handler(CommandHandler("workorders", self.workorders_command))
        self.application.add_handler(CommandHandler("requests", self.requests_command))
        self.application.add_handler(CommandHandler("warehouse", self.warehouse_command))
        self.application.add_handler(CommandHandler("progress", self.progress_command))
        self.application.add_handler(CommandHandler("stats", self.stats_command))
        
        # Обработка callback запросов
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
        
        # Обработка текстовых сообщений
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /start"""
        user = update.effective_user
        telegram_user, created = TelegramUser.objects.get_or_create(
            user_id=user.id,
            defaults={
                'username': user.username,
                'first_name': user.first_name,
                'last_name': user.last_name,
            }
        )
        
        if created:
            # Создаем сессию для нового пользователя
            BotSession.objects.create(user=telegram_user)
        
        welcome_text = f"""
🏗️ Добро пожаловать в систему управления строительным процессом!

👋 Привет, {user.first_name}!

📋 Доступные команды:
/projects - Список проектов
/workorders - Наряды на работы
/requests - Заявки на материалы
/warehouse - Состояние складов
/progress - Прогресс работ
/stats - Статистика
/help - Справка

Выберите команду для начала работы.
        """
        
        keyboard = [
            [InlineKeyboardButton("📊 Проекты", callback_data="projects")],
            [InlineKeyboardButton("🔧 Наряды", callback_data="workorders")],
            [InlineKeyboardButton("📦 Заявки", callback_data="requests")],
            [InlineKeyboardButton("🏪 Склады", callback_data="warehouse")],
            [InlineKeyboardButton("📈 Статистика", callback_data="stats")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_text, reply_markup=reply_markup)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /help"""
        help_text = """
📚 Справка по командам:

🏗️ /projects - Просмотр всех строительных проектов
🔧 /workorders - Список нарядов на работы
📦 /requests - Заявки на материалы
🏪 /warehouse - Состояние складов и материалов
📈 /progress - Отчет о прогрессе работ
📊 /stats - Общая статистика
❓ /help - Эта справка

💡 Используйте кнопки меню для быстрой навигации.
        """
        await update.message.reply_text(help_text)
    
    async def projects_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /projects"""
        projects = СМР.objects.all().order_by('-start_date')[:10]
        
        if not projects:
            await update.message.reply_text("📭 Проекты не найдены.")
            return
        
        text = "🏗️ Список проектов:\n\n"
        keyboard = []
        
        for project in projects:
            status_emoji = {
                'planning': '📋',
                'in_progress': '🚧',
                'completed': '✅',
                'suspended': '⏸️'
            }.get(project.status, '❓')
            
            text += f"{status_emoji} {project.name}\n"
            text += f"📍 {project.address}\n"
            text += f"📅 {project.start_date.strftime('%d.%m.%Y')}"
            if project.end_date:
                text += f" - {project.end_date.strftime('%d.%m.%Y')}"
            text += f"\n👤 {project.manager.get_full_name() if project.manager else 'Не назначен'}\n\n"
            
            keyboard.append([InlineKeyboardButton(
                f"📋 {project.name[:20]}...", 
                callback_data=f"project_{project.id}"
            )])
        
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="main_menu")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(text, reply_markup=reply_markup)
    
    async def workorders_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /workorders"""
        work_orders = WorkOrder.objects.select_related('project', 'contractor').order_by('-created_at')[:10]
        
        if not work_orders:
            await update.message.reply_text("📭 Наряды на работы не найдены.")
            return
        
        text = "🔧 Наряды на работы:\n\n"
        keyboard = []
        
        for wo in work_orders:
            status_emoji = {
                'new': '🆕',
                'in_progress': '🚧',
                'completed': '✅',
                'cancelled': '❌'
            }.get(wo.status, '❓')
            
            text += f"{status_emoji} {wo.title}\n"
            text += f"🏗️ {wo.project.name}\n"
            text += f"👷 {wo.contractor.name}\n"
            text += f"📊 Прогресс: {wo.progress}%\n"
            text += f"📅 {wo.planned_start.strftime('%d.%m.%Y')} - {wo.planned_end.strftime('%d.%m.%Y')}\n\n"
            
            keyboard.append([InlineKeyboardButton(
                f"🔧 {wo.title[:20]}...", 
                callback_data=f"workorder_{wo.id}"
            )])
        
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="main_menu")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(text, reply_markup=reply_markup)
    
    async def requests_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /requests"""
        requests = MaterialRequest.objects.select_related('material', 'work_order', 'warehouse').order_by('-requested_at')[:10]
        
        if not requests:
            await update.message.reply_text("📭 Заявки на материалы не найдены.")
            return
        
        text = "📦 Заявки на материалы:\n\n"
        keyboard = []
        
        for req in requests:
            status_emoji = {
                'new': '🆕',
                'approved': '✅',
                'in_progress': '🚧',
                'completed': '✅',
                'cancelled': '❌'
            }.get(req.status, '❓')
            
            text += f"{status_emoji} {req.material.name}\n"
            text += f"📊 {req.quantity} {req.material.unit}\n"
            text += f"🔧 {req.work_order.title}\n"
            text += f"🏪 {req.warehouse.name}\n"
            text += f"👤 {req.requested_by.get_full_name()}\n"
            text += f"📅 {req.requested_at.strftime('%d.%m.%Y %H:%M')}\n\n"
            
            keyboard.append([InlineKeyboardButton(
                f"📦 {req.material.name[:20]}...", 
                callback_data=f"request_{req.id}"
            )])
        
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="main_menu")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(text, reply_markup=reply_markup)
    
    async def warehouse_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /warehouse"""
        # Показываем материалы с низким запасом
        low_stock = WarehouseTMC.objects.filter(
            quantity__lte=F('min_quantity')
        ).select_related('tmc', 'warehouse')[:10]
        
        text = "🏪 Состояние складов:\n\n"
        
        if low_stock:
            text += "⚠️ Материалы с низким запасом:\n\n"
            for item in low_stock:
                text += f"📦 {item.tmc.name}\n"
                text += f"🏪 {item.warehouse.name}\n"
                text += f"📊 {item.quantity} / {item.min_quantity} {item.tmc.unit}\n\n"
        else:
            text += "✅ Все материалы в норме\n\n"
        
        # Общая статистика складов
        total_materials = WarehouseTMC.objects.count()
        low_stock_count = WarehouseTMC.objects.filter(
            quantity__lte=F('min_quantity')
        ).count()
        
        text += f"📊 Статистика:\n"
        text += f"📦 Всего позиций: {total_materials}\n"
        text += f"⚠️ Низкий запас: {low_stock_count}\n"
        
        keyboard = [
            [InlineKeyboardButton("📦 Все материалы", callback_data="warehouse_all")],
            [InlineKeyboardButton("⚠️ Низкий запас", callback_data="warehouse_low")],
            [InlineKeyboardButton("🔙 Назад", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(text, reply_markup=reply_markup)
    
    async def progress_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /progress"""
        # Показываем последние отчеты о прогрессе
        progress_reports = WorkProgress.objects.select_related('work_order', 'reported_by').order_by('-reported_at')[:5]
        
        if not progress_reports:
            await update.message.reply_text("📭 Отчеты о прогрессе не найдены.")
            return
        
        text = "📈 Последние отчеты о прогрессе:\n\n"
        
        for report in progress_reports:
            text += f"🔧 {report.work_order.title}\n"
            text += f"📊 Прогресс: {report.progress_percent}%\n"
            text += f"👤 {report.reported_by.get_full_name()}\n"
            text += f"📅 {report.reported_at.strftime('%d.%m.%Y %H:%M')}\n"
            text += f"📝 {report.description[:100]}...\n\n"
        
        keyboard = [
            [InlineKeyboardButton("📊 Все отчеты", callback_data="progress_all")],
            [InlineKeyboardButton("🔙 Назад", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(text, reply_markup=reply_markup)
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /stats"""
        # Собираем статистику
        total_projects = Project.objects.count()
        active_projects = Project.objects.filter(status='in_progress').count()
        completed_projects = Project.objects.filter(status='completed').count()
        
        total_work_orders = WorkOrder.objects.count()
        active_work_orders = WorkOrder.objects.filter(status='in_progress').count()
        completed_work_orders = WorkOrder.objects.filter(status='completed').count()
        
        pending_requests = MaterialRequest.objects.filter(status='new').count()
        approved_requests = MaterialRequest.objects.filter(status='approved').count()
        
        low_stock_materials = WarehouseTMC.objects.filter(
            quantity__lte=F('min_quantity')
        ).count()
        
        text = "📊 Общая статистика:\n\n"
        
        text += "🏗️ Проекты:\n"
        text += f"📋 Всего: {total_projects}\n"
        text += f"🚧 В работе: {active_projects}\n"
        text += f"✅ Завершено: {completed_projects}\n\n"
        
        text += "🔧 Наряды на работы:\n"
        text += f"📋 Всего: {total_work_orders}\n"
        text += f"🚧 В работе: {active_work_orders}\n"
        text += f"✅ Завершено: {completed_work_orders}\n\n"
        
        text += "📦 Заявки на материалы:\n"
        text += f"🆕 Ожидают: {pending_requests}\n"
        text += f"✅ Одобрены: {approved_requests}\n\n"
        
        text += "🏪 Склады:\n"
        text += f"⚠️ Низкий запас: {low_stock_materials} позиций\n"
        
        keyboard = [
            [InlineKeyboardButton("📊 Детальная статистика", callback_data="stats_detailed")],
            [InlineKeyboardButton("🔙 Назад", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(text, reply_markup=reply_markup)
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка нажатий на кнопки"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        if data == "main_menu":
            await self.show_main_menu(query)
        elif data == "projects":
            await self.show_projects(query)
        elif data == "workorders":
            await self.show_workorders(query)
        elif data == "requests":
            await self.show_requests(query)
        elif data == "warehouse":
            await self.show_warehouse(query)
        elif data == "stats":
            await self.show_stats(query)
        elif data.startswith("project_"):
            project_id = int(data.split("_")[1])
            await self.show_project_details(query, project_id)
        elif data.startswith("workorder_"):
            workorder_id = int(data.split("_")[1])
            await self.show_workorder_details(query, workorder_id)
        elif data.startswith("request_"):
            request_id = int(data.split("_")[1])
            await self.show_request_details(query, request_id)
    
    async def show_main_menu(self, query):
        """Показать главное меню"""
        text = "🏗️ Главное меню системы управления строительным процессом"
        
        keyboard = [
            [InlineKeyboardButton("📊 Проекты", callback_data="projects")],
            [InlineKeyboardButton("🔧 Наряды", callback_data="workorders")],
            [InlineKeyboardButton("📦 Заявки", callback_data="requests")],
            [InlineKeyboardButton("🏪 Склады", callback_data="warehouse")],
            [InlineKeyboardButton("📈 Статистика", callback_data="stats")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def show_projects(self, query):
        """Показать проекты"""
        projects = СМР.objects.all().order_by('-start_date')[:10]
        
        if not projects:
            await query.edit_message_text("📭 Проекты не найдены.")
            return
        
        text = "🏗️ Список проектов:\n\n"
        keyboard = []
        
        for project in projects:
            status_emoji = {
                'planning': '📋',
                'in_progress': '🚧',
                'completed': '✅',
                'suspended': '⏸️'
            }.get(project.status, '❓')
            
            text += f"{status_emoji} {project.name}\n"
            text += f"📍 {project.address}\n"
            text += f"📅 {project.start_date.strftime('%d.%m.%Y')}"
            if project.end_date:
                text += f" - {project.end_date.strftime('%d.%m.%Y')}"
            text += f"\n👤 {project.manager.get_full_name() if project.manager else 'Не назначен'}\n\n"
            
            keyboard.append([InlineKeyboardButton(
                f"📋 {project.name[:20]}...", 
                callback_data=f"project_{project.id}"
            )])
        
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="main_menu")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def show_workorders(self, query):
        """Показать наряды на работы"""
        work_orders = WorkOrder.objects.select_related('project', 'contractor').order_by('-created_at')[:10]
        
        if not work_orders:
            await query.edit_message_text("📭 Наряды на работы не найдены.")
            return
        
        text = "🔧 Наряды на работы:\n\n"
        keyboard = []
        
        for wo in work_orders:
            status_emoji = {
                'new': '🆕',
                'in_progress': '🚧',
                'completed': '✅',
                'cancelled': '❌'
            }.get(wo.status, '❓')
            
            text += f"{status_emoji} {wo.title}\n"
            text += f"🏗️ {wo.project.name}\n"
            text += f"👷 {wo.contractor.name}\n"
            text += f"📊 Прогресс: {wo.progress}%\n"
            text += f"📅 {wo.planned_start.strftime('%d.%m.%Y')} - {wo.planned_end.strftime('%d.%m.%Y')}\n\n"
            
            keyboard.append([InlineKeyboardButton(
                f"🔧 {wo.title[:20]}...", 
                callback_data=f"workorder_{wo.id}"
            )])
        
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="main_menu")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def show_requests(self, query):
        """Показать заявки на материалы"""
        requests = MaterialRequest.objects.select_related('material', 'work_order', 'warehouse').order_by('-requested_at')[:10]
        
        if not requests:
            await query.edit_message_text("📭 Заявки на материалы не найдены.")
            return
        
        text = "📦 Заявки на материалы:\n\n"
        keyboard = []
        
        for req in requests:
            status_emoji = {
                'new': '🆕',
                'approved': '✅',
                'in_progress': '🚧',
                'completed': '✅',
                'cancelled': '❌'
            }.get(req.status, '❓')
            
            text += f"{status_emoji} {req.material.name}\n"
            text += f"📊 {req.quantity} {req.material.unit}\n"
            text += f"🔧 {req.work_order.title}\n"
            text += f"🏪 {req.warehouse.name}\n"
            text += f"👤 {req.requested_by.get_full_name()}\n"
            text += f"📅 {req.requested_at.strftime('%d.%m.%Y %H:%M')}\n\n"
            
            keyboard.append([InlineKeyboardButton(
                f"📦 {req.material.name[:20]}...", 
                callback_data=f"request_{req.id}"
            )])
        
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="main_menu")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def show_warehouse(self, query):
        """Показать состояние складов"""
        low_stock = WarehouseTMC.objects.filter(
            quantity__lte=F('min_quantity')
        ).select_related('tmc', 'warehouse')[:10]
        
        text = "🏪 Состояние складов:\n\n"
        
        if low_stock:
            text += "⚠️ Материалы с низким запасом:\n\n"
            for item in low_stock:
                text += f"📦 {item.tmc.name}\n"
                text += f"🏪 {item.warehouse.name}\n"
                text += f"📊 {item.quantity} / {item.min_quantity} {item.tmc.unit}\n\n"
        else:
            text += "✅ Все материалы в норме\n\n"
        
        total_materials = WarehouseTMC.objects.count()
        low_stock_count = WarehouseTMC.objects.filter(
            quantity__lte=F('min_quantity')
        ).count()
        
        text += f"📊 Статистика:\n"
        text += f"📦 Всего позиций: {total_materials}\n"
        text += f"⚠️ Низкий запас: {low_stock_count}\n"
        
        keyboard = [
            [InlineKeyboardButton("📦 Все материалы", callback_data="warehouse_all")],
            [InlineKeyboardButton("⚠️ Низкий запас", callback_data="warehouse_low")],
            [InlineKeyboardButton("🔙 Назад", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def show_stats(self, query):
        """Показать статистику"""
        total_projects = СМР.objects.count()
        active_projects = СМР.objects.filter(status='in_progress').count()
        completed_projects = СМР.objects.filter(status='completed').count()
        
        total_work_orders = WorkOrder.objects.count()
        active_work_orders = WorkOrder.objects.filter(status='in_progress').count()
        completed_work_orders = WorkOrder.objects.filter(status='completed').count()
        
        pending_requests = MaterialRequest.objects.filter(status='new').count()
        approved_requests = MaterialRequest.objects.filter(status='approved').count()
        
        low_stock_materials = WarehouseTMC.objects.filter(
            quantity__lte=F('min_quantity')
        ).count()
        
        text = "📊 Общая статистика:\n\n"
        
        text += "🏗️ Проекты:\n"
        text += f"📋 Всего: {total_projects}\n"
        text += f"🚧 В работе: {active_projects}\n"
        text += f"✅ Завершено: {completed_projects}\n\n"
        
        text += "🔧 Наряды на работы:\n"
        text += f"📋 Всего: {total_work_orders}\n"
        text += f"🚧 В работе: {active_work_orders}\n"
        text += f"✅ Завершено: {completed_work_orders}\n\n"
        
        text += "📦 Заявки на материалы:\n"
        text += f"🆕 Ожидают: {pending_requests}\n"
        text += f"✅ Одобрены: {approved_requests}\n\n"
        
        text += "🏪 Склады:\n"
        text += f"⚠️ Низкий запас: {low_stock_materials} позиций\n"
        
        keyboard = [
            [InlineKeyboardButton("📊 Детальная статистика", callback_data="stats_detailed")],
            [InlineKeyboardButton("🔙 Назад", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def show_project_details(self, query, project_id):
        """Показать детали проекта"""
        try:
            project = СМР.objects.get(id=project_id)
        except СМР.DoesNotExist:
            await query.edit_message_text("❌ Проект не найден.")
            return
        
        work_orders = project.workorder_set.select_related('contractor').order_by('-created_at')[:5]
        
        status_emoji = {
            'planning': '📋',
            'in_progress': '🚧',
            'completed': '✅',
            'suspended': '⏸️'
        }.get(project.status, '❓')
        
        text = f"{status_emoji} {project.name}\n\n"
        text += f"📍 Адрес: {project.address}\n"
        text += f"📅 Начало: {project.start_date.strftime('%d.%m.%Y')}\n"
        if project.end_date:
            text += f"📅 Окончание: {project.end_date.strftime('%d.%m.%Y')}\n"
        text += f"👤 Прораб: {project.manager.get_full_name() if project.manager else 'Не назначен'}\n"
        text += f"📝 Описание: {project.description[:200]}...\n\n"
        
        if work_orders:
            text += "🔧 Наряды на работы:\n"
            for wo in work_orders:
                text += f"• {wo.title} - {wo.contractor.name} ({wo.progress}%)\n"
        
        keyboard = [
            [InlineKeyboardButton("🔙 К проектам", callback_data="projects")],
            [InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def show_workorder_details(self, query, workorder_id):
        """Показать детали наряда на работу"""
        try:
            work_order = WorkOrder.objects.select_related('project', 'contractor').get(id=workorder_id)
        except WorkOrder.DoesNotExist:
            await query.edit_message_text("❌ Наряд на работу не найден.")
            return
        
        status_emoji = {
            'new': '🆕',
            'in_progress': '🚧',
            'completed': '✅',
            'cancelled': '❌'
        }.get(work_order.status, '❓')
        
        text = f"{status_emoji} {work_order.title}\n\n"
        text += f"🏗️ Проект: {work_order.project.name}\n"
        text += f"👷 Контрагент: {work_order.contractor.name}\n"
        text += f"📊 Прогресс: {work_order.progress}%\n"
        text += f"📅 Планируемые даты: {work_order.planned_start.strftime('%d.%m.%Y')} - {work_order.planned_end.strftime('%d.%m.%Y')}\n"
        if work_order.actual_start:
            text += f"📅 Фактическое начало: {work_order.actual_start.strftime('%d.%m.%Y')}\n"
        if work_order.actual_end:
            text += f"📅 Фактическое окончание: {work_order.actual_end.strftime('%d.%m.%Y')}\n"
        text += f"📝 Описание: {work_order.description[:200]}...\n\n"
        
        # Заявки на материалы
        requests = work_order.materialrequest_set.select_related('material', 'warehouse')[:3]
        if requests:
            text += "📦 Последние заявки на материалы:\n"
            for req in requests:
                text += f"• {req.material.name} - {req.quantity} {req.material.unit}\n"
        
        keyboard = [
            [InlineKeyboardButton("🔙 К нарядам", callback_data="workorders")],
            [InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def show_request_details(self, query, request_id):
        """Показать детали заявки на материалы"""
        try:
            request = MaterialRequest.objects.select_related('material', 'work_order', 'warehouse', 'requested_by').get(id=request_id)
        except MaterialRequest.DoesNotExist:
            await query.edit_message_text("❌ Заявка на материалы не найдена.")
            return
        
        status_emoji = {
            'new': '🆕',
            'approved': '✅',
            'in_progress': '🚧',
            'completed': '✅',
            'cancelled': '❌'
        }.get(request.status, '❓')
        
        text = f"{status_emoji} Заявка на материалы\n\n"
        text += f"📦 Материал: {request.material.name}\n"
        text += f"📊 Количество: {request.quantity} {request.material.unit}\n"
        text += f"🔧 Наряд: {request.work_order.title}\n"
        text += f"🏪 Склад: {request.warehouse.name}\n"
        text += f"👤 Запросил: {request.requested_by.get_full_name()}\n"
        text += f"📅 Дата запроса: {request.requested_at.strftime('%d.%m.%Y %H:%M')}\n"
        if request.approved_by:
            text += f"✅ Одобрил: {request.approved_by.get_full_name()}\n"
            text += f"📅 Дата одобрения: {request.approved_at.strftime('%d.%m.%Y %H:%M')}\n"
        if request.notes:
            text += f"📝 Примечания: {request.notes}\n"
        
        keyboard = [
            [InlineKeyboardButton("🔙 К заявкам", callback_data="requests")],
            [InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка текстовых сообщений"""
        await update.message.reply_text(
            "💡 Используйте команды для навигации:\n"
            "/start - Главное меню\n"
            "/help - Справка\n"
            "/projects - Проекты\n"
            "/workorders - Наряды\n"
            "/requests - Заявки\n"
            "/warehouse - Склады\n"
            "/stats - Статистика"
        )
    
    def run(self):
        """Запуск бота"""
        logger.info("Запуск телеграм бота...")
        self.application.run_polling()
    
    def stop(self):
        """Остановка бота"""
        logger.info("Остановка телеграм бота...")
        self.application.stop()


# Создание экземпляра бота
bot = ConstructionBot() 