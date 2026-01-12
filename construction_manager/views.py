from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q

# Импорт моделей из разных приложений с обработкой ошибок
try:
    from production.models import СМР, WorkOrder, MaterialRequest
except ImportError:
    СМР = None
    WorkOrder = None
    MaterialRequest = None

try:
    from participants.models import Organization, Employee
except ImportError:
    Organization = None
    Employee = None

try:
    from supply.models import TMC, Document
except ImportError:
    TMC = None
    Document = None

try:
    from finance.models import Budget, Invoice, Payment
except ImportError:
    Budget = None
    Invoice = None
    Payment = None

try:
    from pto.models import ProjectP, TechnicalDocument
except ImportError:
    ProjectP = None
    TechnicalDocument = None

try:
    from supply.notifications.models import ActivityLog
except ImportError:
    ActivityLog = None


def main_dashboard(request):
    """Главная страница - лендинг для неавторизованных, дашборд для авторизованных"""
    
    if not request.user.is_authenticated:
        # Показываем лендинг для неавторизованных пользователей
        return render(request, 'landing.html')
    
    # Для авторизованных пользователей показываем дашборд
    return render_dashboard(request)


def render_dashboard(request):
    """Рендерит дашборд для авторизованных пользователей"""
    
    # Статистика проектов (СМР)
    total_projects = СМР.objects.count() if СМР else 0
    active_projects = СМР.objects.filter(status='in_progress').count() if СМР else 0
    
    # Статистика работ
    total_work_orders = WorkOrder.objects.count() if WorkOrder else 0
    active_work_orders = WorkOrder.objects.filter(status='in_progress').count() if WorkOrder else 0
    
    # Статистика заявок на материалы
    material_requests = MaterialRequest.objects.count() if MaterialRequest else 0
    pending_material_requests = MaterialRequest.objects.filter(status='new').count() if MaterialRequest else 0
    
    # Статистика участников
    total_participants = Organization.objects.count() if Organization else 0
    active_participants = Organization.objects.filter(status='active').count() if Organization else 0
    
    # Статистика ТМЦ
    total_tmc = TMC.objects.filter(is_active=True).count() if TMC else 0
    
    # Статистика документов
    total_documents = Document.objects.count() if Document else 0
    
    # Статистика бюджетов
    total_budgets = Budget.objects.count() if Budget else 0
    
    # Статистика счетов
    total_invoices = Invoice.objects.count() if Invoice else 0
    paid_invoices = Invoice.objects.filter(status='paid').count() if Invoice else 0
    
    # Статистика проектов-П
    total_pto_projects = ProjectP.objects.count() if ProjectP else 0
    
    # Статистика технических документов
    total_tech_documents = TechnicalDocument.objects.count() if TechnicalDocument else 0
    
    context = {
        'total_projects': total_projects,
        'active_projects': active_projects,
        'total_work_orders': total_work_orders,
        'active_work_orders': active_work_orders,
        'material_requests': material_requests,
        'pending_material_requests': pending_material_requests,
        'total_participants': total_participants,
        'active_participants': active_participants,
        'total_tmc': total_tmc,
        'total_documents': total_documents,
        'total_budgets': total_budgets,
        'total_invoices': total_invoices,
        'paid_invoices': paid_invoices,
        'total_pto_projects': total_pto_projects,
        'total_tech_documents': total_tech_documents,
    }
    
    return render(request, 'dashboard.html', context)
