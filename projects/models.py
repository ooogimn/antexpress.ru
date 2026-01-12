from django.db import models
from django.conf import settings
from participants.models import Employee, Organization, ProjectParticipation, OrganizationProjectParticipation
from production.models import СМР

"""Обзор проекта СМР с участниками"""
class ProjectOverview(models.Model):
    smr_project = models.OneToOneField(СМР, on_delete=models.CASCADE, verbose_name='Проект СМР', related_name='overview')
    
    # Статистика по участникам
    total_employees = models.PositiveIntegerField('Всего сотрудников', default=0)
    total_organizations = models.PositiveIntegerField('Всего организаций', default=0)
    active_employees = models.PositiveIntegerField('Активных сотрудников', default=0)
    active_organizations = models.PositiveIntegerField('Активных организаций', default=0)
    
    # Прогресс проекта
    completion_percentage = models.DecimalField('Процент выполнения', max_digits=5, decimal_places=2, default=0)
    current_phase = models.CharField('Текущая фаза', max_length=100, blank=True)
    
    # Финансовые показатели
    budget_utilization = models.DecimalField('Использование бюджета (%)', max_digits=5, decimal_places=2, default=0)
    
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Обзор проекта'
        verbose_name_plural = 'Обзоры проектов'
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Обзор проекта: {self.smr_project.name}"
    
    def update_statistics(self):
        """Обновление статистики проекта"""
        # Подсчет сотрудников
        employee_participations = ProjectParticipation.objects.filter(
            smr_project=self.smr_project,
            is_active=True
        )
        self.total_employees = employee_participations.count()
        self.active_employees = employee_participations.filter(is_active=True).count()
        
        # Подсчет организаций
        org_participations = OrganizationProjectParticipation.objects.filter(
            smr_project=self.smr_project,
            is_active=True
        )
        self.total_organizations = org_participations.count()
        self.active_organizations = org_participations.filter(is_active=True).count()
        
        # Расчет процента выполнения
        if self.smr_project.start_date and self.smr_project.end_date:
            from datetime import date
            today = date.today()
            total_days = (self.smr_project.end_date - self.smr_project.start_date).days
            if total_days > 0:
                elapsed_days = (today - self.smr_project.start_date).days
                self.completion_percentage = min(100, max(0, (elapsed_days / total_days) * 100))
        
        # Расчет использования бюджета
        if self.smr_project.planned_cost and self.smr_project.actual_cost:
            self.budget_utilization = (self.smr_project.actual_cost / self.smr_project.planned_cost) * 100
        
        self.save()
    
    def get_employee_participations(self):
        """Получить все участия сотрудников в проекте"""
        return ProjectParticipation.objects.filter(
            smr_project=self.smr_project
        ).select_related('employee').order_by('employee__last_name')
    
    def get_organization_participations(self):
        """Получить все участия организаций в проекте"""
        return OrganizationProjectParticipation.objects.filter(
            smr_project=self.smr_project
        ).select_related('organization').order_by('organization__name')
