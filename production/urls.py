from django.urls import path
from . import views
from . import landing_views

app_name = 'production'

urlpatterns = [
    # Дашборд
    path('', views.smr_dashboard, name='smr_dashboard'),
    # СМР
    path('smr/', views.smr_list, name='smr_list'),
    path('smr/create/', views.smr_create, name='smr_create'),
    path('smr/<int:pk>/', views.smr_detail, name='smr_detail'),
    path('smr/<int:pk>/edit/', views.smr_edit, name='smr_edit'),
    path('smr/<int:pk>/delete/', views.smr_delete, name='smr_delete'),
    # Разделы
    path('sections/create/', views.section_create, name='section_create'),
    path('sections/<int:pk>/edit/', views.section_edit, name='section_edit'),
    # Подразделы
    path('subsections/create/', views.subsection_create, name='subsection_create'),
    path('subsections/<int:pk>/edit/', views.subsection_edit, name='subsection_edit'),
    # Виды работ
    path('work-types/create/', views.work_type_create, name='work_type_create'),
    path('work-types/<int:pk>/edit/', views.work_type_edit, name='work_type_edit'),
    #  Подвиды работ
    path('work-subtypes/create/', views.work_subtype_create, name='work_subtype_create'),
    path('work-subtypes/<int:pk>/edit/', views.work_subtype_edit, name='work_subtype_edit'),
    # Наряды на работу
    path('work-orders/', views.work_order_list, name='work_order_list'),
    path('work-orders/create/', views.work_order_create, name='work_order_create'),
    path('work-orders/create/from-work-type/<int:work_type_id>/', views.work_order_create_from_work_type, name='work_order_create_from_work_type'),
    path('work-orders/create/from-work-subtype/<int:work_subtype_id>/', views.work_order_create_from_work_subtype, name='work_order_create_from_work_subtype'),
    path('work-orders/<int:pk>/', views.work_order_detail, name='work_order_detail'),
    path('work-orders/<int:pk>/edit/', views.work_order_edit, name='work_order_edit'),
    # Заявки на материалы из наряда
    path('work-orders/<int:work_order_id>/material-request/', views.create_material_request_from_work_order, name='create_material_request_from_work_order'),
    # API для получения подвидов работ
    path('api/work-types/<int:work_type_id>/subtypes/', views.get_work_type_subtypes, name='get_work_type_subtypes'),
    # Заявки на материалы
    path('material-requests/', views.material_request_list, name='material_request_list'),
    path('material-requests/create/', views.material_request_create, name='material_request_create'),
    path('material-requests/<int:pk>/', views.material_request_detail, name='material_request_detail'),
    path('material-requests/<int:pk>/edit/', views.material_request_edit, name='material_request_edit'),
    # Расходы материалов
    path('material-consumption/', views.material_consumption_list, name='material_consumption_list'),
    path('material-consumption/create/', views.material_consumption_create, name='material_consumption_create'),
    path('material-consumption/<int:pk>/edit/', views.material_consumption_edit, name='material_consumption_edit'),
    # Проекты (временно отключены)
    # path('projects/', views.project_list, name='project_list'),
    # path('projects/create/', views.project_create, name='project_create'),
    # path('projects/<int:pk>/', views.project_detail, name='project_detail'),
    # path('projects/<int:pk>/edit/', views.project_edit, name='project_edit'),
    # path('projects/<int:pk>/delete/', views.project_delete, name='project_delete'),
    # Excel экспорт/импорт
    path('smr/<int:pk>/export-excel/', views.export_project_to_excel, name='export_project_to_excel'),
    path('import-excel/', views.import_project_from_excel, name='import_project_from_excel'),
    path('download-template/', views.download_import_template, name='download_import_template'),
    # Удаление элементов
    path('sections/<int:pk>/delete/', views.section_delete, name='section_delete'),
    path('subsections/<int:pk>/delete/', views.subsection_delete, name='subsection_delete'),
    path('work-types/<int:pk>/delete/', views.work_type_delete, name='work_type_delete'),
    path('work-subtypes/<int:pk>/delete/', views.work_subtype_delete, name='work_subtype_delete'),
    path('works/<int:pk>/delete/', views.work_delete, name='work_delete'),
    path('work-materials/<int:pk>/delete/', views.work_material_delete, name='work_material_delete'),
    # Новые URL-маршруты для лендинга
    path('landing/projects/', landing_views.landing_projects, name='landing_projects'),
    path('project/<int:project_id>/gallery/', landing_views.project_gallery, name='project_gallery'),
    
    # URL-маршруты для управления медиафайлами
    path('project/<int:project_id>/media/upload/', landing_views.project_media_upload, name='project_media_upload'),
    path('project/media/<int:media_id>/edit/', landing_views.project_media_edit, name='project_media_edit'),
    path('project/media/<int:media_id>/delete/', landing_views.project_media_delete, name='project_media_delete'),
] 




