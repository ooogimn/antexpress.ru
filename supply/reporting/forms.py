from django import forms
from .models import Report, Dashboard, DashboardWidget, ReportSchedule
from django.contrib.auth import get_user_model

User = get_user_model()


class ReportForm(forms.ModelForm):
    """Форма для отчета"""
    class Meta:
        model = Report
        fields = ['name', 'description', 'report_type', 'parameters']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название отчета'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание отчета'}),
            'report_type': forms.Select(attrs={'class': 'form-control'}),
            'parameters': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'JSON параметры'}),
        }


class DashboardForm(forms.ModelForm):
    """Форма для дашборда"""
    class Meta:
        model = Dashboard
        fields = ['name', 'description', 'is_default', 'is_active', 'layout']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название дашборда'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание дашборда'}),
            'is_default': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'layout': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'JSON макет'}),
        }


class DashboardWidgetForm(forms.ModelForm):
    """Форма для виджета дашборда"""
    class Meta:
        model = DashboardWidget
        fields = [
            'dashboard', 'name', 'widget_type', 'position', 'size',
            'configuration', 'data_source', 'is_active'
        ]
        widgets = {
            'dashboard': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название виджета'}),
            'widget_type': forms.Select(attrs={'class': 'form-control'}),
            'position': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'size': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Размер виджета'}),
            'configuration': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'JSON конфигурация'}),
            'data_source': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Источник данных'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['dashboard'].queryset = Dashboard.objects.filter(is_active=True)


class ReportScheduleForm(forms.ModelForm):
    """Форма для расписания отчета"""
    class Meta:
        model = ReportSchedule
        fields = [
            'name', 'report', 'frequency', 'start_date', 'end_date',
            'recipients', 'status'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название расписания'}),
            'report': forms.Select(attrs={'class': 'form-control'}),
            'frequency': forms.Select(attrs={'class': 'form-control'}),
            'start_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'end_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'recipients': forms.SelectMultiple(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['recipients'].queryset = User.objects.filter(is_active=True)


# Формы фильтрации
class ReportFilterForm(forms.Form):
    """Форма фильтрации отчетов"""
    report_type = forms.ChoiceField(
        choices=[('', 'Все типы')] + Report.TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    status = forms.ChoiceField(
        choices=[('', 'Все статусы')] + Report.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    created_at_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    created_at_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Поиск по названию или описанию'})
    )
