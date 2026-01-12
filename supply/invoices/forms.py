from django import forms
from django.core.validators import MinValueValidator
from decimal import Decimal
from .models import Invoice, InvoiceItem, Payment, PaymentSchedule
from supply.core.models import TMC
from participants.models import Organization
from production.models import СМР


class InvoiceForm(forms.ModelForm):
    """Форма для создания/редактирования счета"""

    class Meta:
        model = Invoice
        fields = [
            'number', 'contractor', 'smr', 'invoice_date', 'due_date',
            'notes', 'file'
        ]
        widgets = {
            'number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Номер счета'}),
            'contractor': forms.Select(attrs={'class': 'form-select'}),
            'smr': forms.Select(attrs={'class': 'form-select'}),
            'invoice_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Примечания'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Фильтруем только активные СМР
        self.fields['smr'].queryset = СМР.objects.filter(status__in=['planning', 'in_progress'])
        self.fields['smr'].empty_label = "Выберите проект СМР (необязательно)"
        self.fields['contractor'].queryset = Organization.objects.filter(status='active')


class InvoiceItemForm(forms.ModelForm):
    """Форма для позиции счета"""
    class Meta:
        model = InvoiceItem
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


class PaymentForm(forms.ModelForm):
    """Форма для платежа"""
    class Meta:
        model = Payment
        fields = [
            'invoice', 'amount', 'payment_type', 'payment_date', 'status',
            'reference_number', 'notes'
        ]
        widgets = {
            'invoice': forms.Select(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'payment_type': forms.Select(attrs={'class': 'form-control'}),
            'payment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'reference_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Номер платежного поручения'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Примечания'}),
        }


class PaymentScheduleForm(forms.ModelForm):
    """Форма для графика платежей"""
    class Meta:
        model = PaymentSchedule
        fields = ['invoice', 'due_date', 'amount', 'notes']
        widgets = {
            'invoice': forms.Select(attrs={'class': 'form-control'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Примечания'}),
        }


# Формы фильтрации
class InvoiceFilterForm(forms.Form):
    """Форма фильтрации счетов"""
    status = forms.ChoiceField(
        choices=[('', 'Все статусы')] + Invoice.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    invoice_date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    invoice_date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    due_date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    due_date_to = forms.DateField(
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
