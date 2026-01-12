from django import forms
from django.core.validators import MinValueValidator
from decimal import Decimal
from .models import DocumentType, Document, DocumentItem, ContractorTMC
from supply.core.models import TMC, Warehouse
from participants.models import Organization, Employee
from production.models import СМР


class DocumentTypeForm(forms.ModelForm):
    """Форма для типа документа"""
    class Meta:
        model = DocumentType
        fields = ['name', 'code', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название типа'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Код типа'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание типа'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class DocumentForm(forms.ModelForm):
    """Форма для создания/редактирования документа"""
    
    class Meta:
        model = Document
        fields = [
            'document_type', 'number', 'date', 'status', 'smr',
            'warehouse_from', 'warehouse_to', 'contractor', 'employee',
            'notes', 'file'
        ]
        widgets = {
            'document_type': forms.Select(attrs={'class': 'form-select'}),
            'number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Номер документа'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'smr': forms.Select(attrs={'class': 'form-select'}),
            'warehouse_from': forms.Select(attrs={'class': 'form-select'}),
            'warehouse_to': forms.Select(attrs={'class': 'form-select'}),
            'contractor': forms.Select(attrs={'class': 'form-select'}),
            'employee': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Примечания'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Фильтруем только активные СМР
        self.fields['smr'].queryset = СМР.objects.filter(status__in=['planning', 'in_progress'])
        self.fields['smr'].empty_label = "Выберите проект СМР (необязательно)"


class DocumentItemForm(forms.ModelForm):
    """Форма для позиции документа"""
    class Meta:
        model = DocumentItem
        fields = ['tmc', 'quantity', 'price', 'notes']
        widgets = {
            'tmc': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Примечания'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tmc'].queryset = TMC.objects.filter(is_active=True)


class ContractorTMCForm(forms.ModelForm):
    """Форма для ТМЦ у контрагента"""
    class Meta:
        model = ContractorTMC
        fields = ['contractor', 'tmc', 'price', 'availability', 'delivery_time', 'notes']
        widgets = {
            'contractor': forms.Select(attrs={'class': 'form-control'}),
            'tmc': forms.Select(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'availability': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'delivery_time': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Примечания'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['contractor'].queryset = Organization.objects.filter(status='active')
        self.fields['tmc'].queryset = TMC.objects.filter(is_active=True)


# Формы фильтрации
class DocumentFilterForm(forms.Form):
    """Форма фильтрации документов"""
    document_type = forms.ModelChoiceField(
        queryset=DocumentType.objects.filter(is_active=True),
        required=False,
        empty_label="Все типы",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    status = forms.ChoiceField(
        choices=[('', 'Все статусы')] + Document.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    warehouse_from = forms.ModelChoiceField(
        queryset=Warehouse.objects.filter(is_active=True),
        required=False,
        empty_label="Все склады",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    warehouse_to = forms.ModelChoiceField(
        queryset=Warehouse.objects.filter(is_active=True),
        required=False,
        empty_label="Все склады",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    contractor = forms.ModelChoiceField(
        queryset=Organization.objects.filter(status='active'),
        required=False,
        empty_label="Все контрагенты",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Поиск по номеру или примечаниям'})
    )
