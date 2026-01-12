# Импорт всех моделей из подмодулей для обратной совместимости

# Core models
from .core.models import (
    TMCCategory, TMCSubcategory, TMC, TMCRecipe, Warehouse, WarehouseTMC
)

# Document models
from .documents.models import (
    DocumentType, Document, DocumentItem, ContractorTMC
)

# Request models
from .requests.models import (
    SupplyRequest, SupplyRequestItem, RequestApproval
)

# Invoice models
from .invoices.models import (
    Invoice, InvoiceItem, Payment, PaymentSchedule
)

# Delivery models
from .deliveries.models import (
    Delivery, DeliveryItem, UPD, UPDItem
)

# Reporting models
from .reporting.models import (
    Report, Dashboard, DashboardWidget, ReportSchedule, ReportExecution
)

# Notification models
from .notifications.models import (
    Notification, NotificationTemplate, NotificationRule, 
    NotificationLog, UserNotificationSettings
)

# Экспорт всех моделей для обратной совместимости
__all__ = [
    # Core
    'TMCCategory', 'TMCSubcategory', 'TMC', 'TMCRecipe', 'Warehouse', 'WarehouseTMC',
    # Documents
    'DocumentType', 'Document', 'DocumentItem', 'ContractorTMC',
    # Requests
    'SupplyRequest', 'SupplyRequestItem', 'RequestApproval',
    # Invoices
    'Invoice', 'InvoiceItem', 'Payment', 'PaymentSchedule',
    # Deliveries
    'Delivery', 'DeliveryItem', 'UPD', 'UPDItem',
    # Reporting
    'Report', 'Dashboard', 'DashboardWidget', 'ReportSchedule', 'ReportExecution',
    # Notifications
    'Notification', 'NotificationTemplate', 'NotificationRule', 
    'NotificationLog', 'UserNotificationSettings',
]
