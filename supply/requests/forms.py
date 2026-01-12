from django import forms
from django.core.validators import MinValueValidator
from decimal import Decimal
from .models import SupplyRequest, SupplyRequestItem, RequestApproval
from django.db.models import Q
from .models import SupplyRequest, SupplyRequestItem, RequestApproval, RequestItemDocument
from participants.models import Employee, Organization
from supply.core.models import TMC
from production.models import СМР


class SupplyRequestForm(forms.ModelForm):
    """Форма для создания/редактирования заявки на поставку"""
    
    class Meta:
        model = SupplyRequest
        fields = [
            'number', 'title', 'description', 'smr', 'priority', 'status',
            'requested_date', 'required_date', 'requester', 'contractor', 'notes'
        ]
        widgets = {
            'number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Номер заявки'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название заявки'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание заявки'}),
            'smr': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'requested_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'required_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'requester': forms.Select(attrs={'class': 'form-select'}),
            'contractor': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Примечания'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Фильтруем только активные СМР
        self.fields['smr'].queryset = СМР.objects.filter(status__in=['planning', 'in_progress'])
        self.fields['smr'].empty_label = "Выберите проект СМР (необязательно)"
        
        # Устанавливаем queryset для связанных полей
        self.fields['requester'].queryset = Employee.objects.filter(status='active')
        self.fields['contractor'].queryset = Organization.objects.filter(status='active')


class SupplyRequestEditForm(forms.ModelForm):
    """Форма для редактирования заявки на поставку"""
    class Meta:
        model = SupplyRequest
        fields = [
            'number', 'title', 'description', 'priority', 'status',
            'requested_date', 'required_date', 'requester', 'contractor', 'notes'
        ]
        widgets = {
            'number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Номер заявки'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название заявки'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Описание заявки'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'requested_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'required_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'requester': forms.Select(attrs={'class': 'form-control'}),
            'contractor': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Примечания'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['contractor'].empty_label = "Выберите поставщика"
        self.fields['contractor'].required = False


class SupplyRequestItemForm(forms.ModelForm):
    """Форма для позиции заявки"""
    class Meta:
        model = SupplyRequestItem
        fields = ['tmc', 'quantity', 'estimated_price', 'notes']
        widgets = {
            'tmc': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'estimated_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Примечания'}),
        }


class RequestApprovalForm(forms.ModelForm):
    """Форма для утверждения заявки"""
    class Meta:
        model = RequestApproval
        fields = ['approved', 'comments']
        widgets = {
            'approved': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'comments': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Комментарии к утверждению'}),
        }


class RequestItemDocumentForm(forms.ModelForm):
    """Форма для документа позиции заявки"""
    class Meta:
        model = RequestItemDocument
        fields = ['document_type', 'title', 'file', 'notes']
        widgets = {
            'document_type': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название документа'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Примечания'}),
        }


# Формы фильтрации
class SupplyRequestFilterForm(forms.Form):
    """Форма фильтрации заявок"""
    priority = forms.ChoiceField(
        choices=[('', 'Все приоритеты')] + SupplyRequest.PRIORITY_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    status = forms.ChoiceField(
        choices=[('', 'Все статусы')] + SupplyRequest.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    requested_date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    requested_date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    required_date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    required_date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    category = forms.ModelChoiceField(
        queryset=None,  # Будет заполнено в __init__
        required=False,
        empty_label="Все категории ТМЦ",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    subcategory = forms.ModelChoiceField(
        queryset=None,  # Будет заполнено в __init__
        required=False,
        empty_label="Все подкатегории ТМЦ",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Поиск по номеру, названию или заявителю'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Импортируем модели здесь, чтобы избежать циклических импортов
        from supply.core.models import TMCCategory, TMCSubcategory
        
        # Заполняем queryset для категорий
        self.fields['category'].queryset = TMCCategory.objects.filter(is_active=True).order_by('name')
        
        # Заполняем queryset для подкатегорий
        self.fields['subcategory'].queryset = TMCSubcategory.objects.filter(is_active=True).select_related('category').order_by('category__name', 'name')


