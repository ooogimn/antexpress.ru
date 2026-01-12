from django import forms
from .models import ProjectP, TechnicalDocument, Drawing, Specification, QualityControl, ProjectSection, StructuralElement, ElementMaterial
from production.models import СМР
from participants.models import Organization


class ProjectPForm(forms.ModelForm):
    """Форма для создания/редактирования проекта-П"""
    
    class Meta:
        model = ProjectP
        fields = ['name', 'description', 'status']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название проекта-П'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание проекта-П'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }


class TechnicalDocumentForm(forms.ModelForm):
    """Форма для создания/редактирования технического документа"""
    
    class Meta:
        model = TechnicalDocument
        fields = ['title', 'document_type', 'project', 'work_order', 'file', 'version', 'description', 'status']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название документа'}),
            'document_type': forms.Select(attrs={'class': 'form-control'}),
            'project': forms.Select(attrs={'class': 'form-control'}),
            'work_order': forms.Select(attrs={'class': 'form-control'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'version': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '1.0'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание документа'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }


class DrawingForm(forms.ModelForm):
    """Форма для создания/редактирования чертежа"""
    
    class Meta:
        model = Drawing
        fields = ['title', 'drawing_type', 'project', 'work_order', 'drawing_number', 'revision', 'scale', 'file', 'description', 'notes']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название чертежа'}),
            'drawing_type': forms.Select(attrs={'class': 'form-control'}),
            'project': forms.Select(attrs={'class': 'form-control'}),
            'work_order': forms.Select(attrs={'class': 'form-control'}),
            'drawing_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'АР-001'}),
            'revision': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'A'}),
            'scale': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '1:100'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание чертежа'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Примечания'}),
        }


class SpecificationForm(forms.ModelForm):
    """Форма для создания/редактирования спецификации"""
    
    class Meta:
        model = Specification
        fields = ['title', 'specification_type', 'project', 'work_order', 'description', 'file']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название спецификации'}),
            'specification_type': forms.Select(attrs={'class': 'form-control'}),
            'project': forms.Select(attrs={'class': 'form-control'}),
            'work_order': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание спецификации'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
        }


class QualityControlForm(forms.ModelForm):
    """Форма для создания/редактирования контроля качества"""
    
    class Meta:
        model = QualityControl
        fields = ['title', 'qc_type', 'project', 'work_order', 'description', 'status', 'planned_date', 'inspector', 'result', 'notes']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название контроля качества'}),
            'qc_type': forms.Select(attrs={'class': 'form-control'}),
            'project': forms.Select(attrs={'class': 'form-control'}),
            'work_order': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание контроля качества'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'planned_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'inspector': forms.Select(attrs={'class': 'form-control'}),
            'result': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Результат проверки'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Примечания'}),
        } 


class ProjectSectionForm(forms.ModelForm):
    """Форма для создания/редактирования раздела проекта-П"""
    
    class Meta:
        model = ProjectSection
        fields = ['name', 'description', 'order']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название раздела'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание раздела'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
        }
    



class StructuralElementForm(forms.ModelForm):
    """Форма для создания/редактирования конструктивного элемента"""
    
    class Meta:
        model = StructuralElement
        fields = ['category', 'name', 'description', 'axis_from', 'axis_to', 'elevation_from', 'elevation_to', 'order']
        widgets = {
            'category': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: Фундамент, Стены, Перекрытия'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Наименование конструктивного элемента'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание элемента'}),
            'axis_from': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'А-1'}),
            'axis_to': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Б-5'}),
            'elevation_from': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '2.500', 'step': '0.001'}),
            'elevation_to': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '5.800', 'step': '0.001'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
        }


class ElementMaterialForm(forms.ModelForm):
    """Форма для создания/редактирования материала элемента"""
    
    class Meta:
        model = ElementMaterial
        fields = ['name', 'unit', 'quantity', 'description', 'notes', 'order']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Наименование материала'}),
            'unit': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'шт, м³, кг, м²'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0.00', 'step': '0.01'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Описание материала'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Примечания'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
        } 
