from django import forms
from django.core.validators import MinValueValidator
from decimal import Decimal
from .models import TMCCategory, TMCSubcategory, TMC, TMCRecipe, Warehouse, WarehouseTMC


class TMCCategoryForm(forms.ModelForm):
    """Форма для категории ТМЦ"""
    class Meta:
        model = TMCCategory
        fields = ['name', 'code', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название категории'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Код категории'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание категории'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TMCSubcategoryForm(forms.ModelForm):
    """Форма для подкатегории ТМЦ"""
    class Meta:
        model = TMCSubcategory
        fields = ['category', 'name', 'code', 'description', 'is_active']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название подкатегории'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Код подкатегории'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание подкатегории'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TMCForm(forms.ModelForm):
    """Форма для ТМЦ"""
    class Meta:
        model = TMC
        fields = [
            'subcategory', 'code', 'name', 'description', 'specifications', 'unit',
            'purchase_price', 'sale_price', 'own_price', 'is_multi_component',
            'weight', 'dimensions', 'is_active'
        ]
        widgets = {
            'subcategory': forms.Select(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Код ТМЦ'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Наименование ТМЦ'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание'}),
            'specifications': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Технические характеристики'}),
            'unit': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Единица измерения'}),
            'purchase_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'sale_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'own_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'is_multi_component': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001', 'min': '0'}),
            'dimensions': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Габариты'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TMCRecipeForm(forms.ModelForm):
    """Форма для рецепта ТМЦ"""
    class Meta:
        model = TMCRecipe
        fields = ['component', 'quantity', 'notes']
        widgets = {
            'component': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Примечания'}),
        }


class WarehouseForm(forms.ModelForm):
    """Форма для склада"""
    class Meta:
        model = Warehouse
        fields = ['name', 'code', 'address', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название склада'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Код склада'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Адрес склада'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class WarehouseTMCForm(forms.ModelForm):
    """Форма для ТМЦ на складе"""
    class Meta:
        model = WarehouseTMC
        fields = ['tmc', 'quantity', 'min_quantity', 'max_quantity', 'average_price']
        widgets = {
            'tmc': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'min_quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'max_quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'average_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
        }


# Формы фильтрации
class TMCFilterForm(forms.Form):
    """Форма фильтрации ТМЦ"""
    category = forms.ModelChoiceField(
        queryset=TMCCategory.objects.filter(is_active=True),
        required=False,
        empty_label="Все категории",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    subcategory = forms.ModelChoiceField(
        queryset=TMCSubcategory.objects.filter(is_active=True),
        required=False,
        empty_label="Все подкатегории",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    is_multi_component = forms.ChoiceField(
        choices=[('', 'Все'), ('True', 'Многокомпонентные'), ('False', 'Однокомпонентные')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Поиск по коду или названию'})
    )


class WarehouseFilterForm(forms.Form):
    """Форма фильтрации складов"""
    is_active = forms.ChoiceField(
        choices=[('', 'Все'), ('True', 'Активные'), ('False', 'Неактивные')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Поиск по коду или названию'})
    )


class QuickTMCForm(forms.ModelForm):
    """Быстрая форма для создания ТМЦ (упрощенная)"""
    class Meta:
        model = TMC
        fields = [
            'subcategory', 'code', 'name', 'unit', 'purchase_price', 'sale_price', 'own_price', 'description'
        ]
        widgets = {
            'subcategory': forms.Select(attrs={'class': 'form-control', 'required': True}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Код ТМЦ', 'required': True}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Наименование ТМЦ', 'required': True}),
            'unit': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Единица измерения', 'required': True}),
            'purchase_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01', 'required': True}),
            'sale_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01', 'required': True}),
            'own_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01', 'required': True}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Краткое описание'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Устанавливаем обязательные поля
        self.fields['subcategory'].empty_label = "Выберите подкатегорию"
        self.fields['subcategory'].required = True

    def save(self, commit=True):
        tmc = super().save(commit=False)
        
        # Устанавливаем значения по умолчанию
        tmc.is_multi_component = False
        tmc.is_active = True
        
        if commit:
            tmc.save()
        return tmc



