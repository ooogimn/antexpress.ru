from django import forms
from django.core.validators import MinValueValidator
from decimal import Decimal
from .models import Delivery, DeliveryItem, UPD, UPDItem
from supply.core.models import TMC, Warehouse
from participants.models import Organization
from production.models import СМР


class DeliveryForm(forms.ModelForm):
    """Форма для создания/редактирования доставки"""
    
    class Meta:
        model = Delivery
        fields = [
            'number', 'delivery_type', 'contractor', 'smr', 'warehouse_from', 'warehouse_to',
            'planned_date', 'actual_date', 'status', 'vehicle_info', 'driver_info', 'notes'
        ]
        widgets = {
            'number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Номер доставки'}),
            'delivery_type': forms.Select(attrs={'class': 'form-select'}),
            'contractor': forms.Select(attrs={'class': 'form-select'}),
            'smr': forms.Select(attrs={'class': 'form-select'}),
            'warehouse_from': forms.Select(attrs={'class': 'form-select'}),
            'warehouse_to': forms.Select(attrs={'class': 'form-select'}),
            'planned_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'actual_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'vehicle_info': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Информация о транспорте'}),
            'driver_info': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Информация о водителе'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Примечания'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Фильтруем только активные СМР
        self.fields['smr'].queryset = СМР.objects.filter(status__in=['planning', 'in_progress'])
        self.fields['smr'].empty_label = "Выберите проект СМР (необязательно)"
        
        # Устанавливаем queryset для связанных полей
        self.fields['contractor'].queryset = Organization.objects.filter(status='active')
        self.fields['warehouse_from'].queryset = Warehouse.objects.filter(is_active=True)
        self.fields['warehouse_to'].queryset = Warehouse.objects.filter(is_active=True)


class DeliveryItemForm(forms.ModelForm):
    """Форма для позиции доставки"""
    class Meta:
        model = DeliveryItem
        fields = ['tmc', 'quantity', 'unit_price', 'notes']
        widgets = {
            'tmc': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Примечания'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tmc'].queryset = TMC.objects.filter(is_active=True)


class UPDForm(forms.ModelForm):
    """Форма для создания/редактирования УПД"""
    
    class Meta:
        model = UPD
        fields = [
            'number', 'delivery', 'contractor', 'smr', 'document_date', 'shipment_date', 
            'status', 'notes'
        ]
        widgets = {
            'number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Номер УПД'}),
            'delivery': forms.Select(attrs={'class': 'form-select'}),
            'contractor': forms.Select(attrs={'class': 'form-select'}),
            'smr': forms.Select(attrs={'class': 'form-select'}),
            'document_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'shipment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Примечания'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Фильтруем только активные СМР
        self.fields['smr'].queryset = СМР.objects.filter(status__in=['planning', 'in_progress'])
        self.fields['smr'].empty_label = "Выберите проект СМР (необязательно)"
        
        # Устанавливаем queryset для связанных полей
        self.fields['contractor'].queryset = Organization.objects.filter(status='active')


class UPDItemForm(forms.ModelForm):
    """Форма для позиции УПД"""
    class Meta:
        model = UPDItem
        fields = ['tmc', 'quantity', 'unit_price', 'notes']
        widgets = {
            'tmc': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Примечания'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tmc'].queryset = TMC.objects.filter(is_active=True)


# Формы фильтрации
class DeliveryFilterForm(forms.Form):
    """Форма фильтрации доставок"""
    delivery_type = forms.ChoiceField(
        choices=[('', 'Все типы')] + Delivery.DELIVERY_TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    status = forms.ChoiceField(
        choices=[('', 'Все статусы')] + Delivery.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    planned_date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    planned_date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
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
