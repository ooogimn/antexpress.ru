from django import forms
from .models import (
    Notification, NotificationTemplate, NotificationRule, 
    UserNotificationSettings
)
from django.contrib.auth import get_user_model

User = get_user_model()


class NotificationForm(forms.ModelForm):
    """Форма для уведомления"""
    class Meta:
        model = Notification
        fields = [
            'recipient', 'notification_type', 'priority', 'title', 'message', 'data'
        ]
        widgets = {
            'recipient': forms.Select(attrs={'class': 'form-control'}),
            'notification_type': forms.Select(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Заголовок уведомления'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Текст сообщения'}),
            'data': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'JSON данные'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['recipient'].queryset = User.objects.filter(is_active=True)


class NotificationTemplateForm(forms.ModelForm):
    """Форма для шаблона уведомления"""
    class Meta:
        model = NotificationTemplate
        fields = [
            'name', 'subject', 'message', 'notification_type', 'variables', 'is_active'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название шаблона'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Тема уведомления'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Текст шаблона'}),
            'notification_type': forms.Select(attrs={'class': 'form-control'}),
            'variables': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'JSON переменные'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class NotificationRuleForm(forms.ModelForm):
    """Форма для правила уведомлений"""
    class Meta:
        model = NotificationRule
        fields = [
            'name', 'event', 'template', 'conditions', 'recipients', 'is_active'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название правила'}),
            'event': forms.Select(attrs={'class': 'form-control'}),
            'template': forms.Select(attrs={'class': 'form-control'}),
            'conditions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'JSON условия'}),
            'recipients': forms.SelectMultiple(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['template'].queryset = NotificationTemplate.objects.filter(is_active=True)
        self.fields['recipients'].queryset = User.objects.filter(is_active=True)


class UserNotificationSettingsForm(forms.ModelForm):
    """Форма для настроек уведомлений пользователя"""
    class Meta:
        model = UserNotificationSettings
        fields = [
            'email_enabled', 'sms_enabled', 'telegram_enabled', 'web_enabled', 'push_enabled',
            'info_enabled', 'success_enabled', 'warning_enabled', 'error_enabled', 'system_enabled',
            'frequency', 'quiet_hours_start', 'quiet_hours_end'
        ]
        widgets = {
            'email_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'sms_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'telegram_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'web_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'push_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'info_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'success_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'warning_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'error_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'system_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'frequency': forms.Select(attrs={'class': 'form-control'}),
            'quiet_hours_start': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'quiet_hours_end': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }


# Формы фильтрации
class NotificationFilterForm(forms.Form):
    """Форма фильтрации уведомлений"""
    notification_type = forms.ChoiceField(
        choices=[('', 'Все типы')] + Notification.TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    priority = forms.ChoiceField(
        choices=[('', 'Все приоритеты')] + Notification.PRIORITY_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    is_read = forms.ChoiceField(
        choices=[('', 'Все'), ('True', 'Прочитанные'), ('False', 'Непрочитанные')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    is_sent = forms.ChoiceField(
        choices=[('', 'Все'), ('True', 'Отправленные'), ('False', 'Неотправленные')],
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
    recipient = forms.ModelChoiceField(
        queryset=User.objects.filter(is_active=True),
        required=False,
        empty_label="Все получатели",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Поиск по заголовку или сообщению'})
    )
