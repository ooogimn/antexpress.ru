from django import forms
from .models import Organization, Employee, OrganizationContact, OrganizationDocument, EmployeeDocument, ProjectParticipation, OrganizationProjectParticipation


class OrganizationForm(forms.ModelForm):
    """Форма для создания и редактирования организации"""
    
    class Meta:
        model = Organization
        fields = [
            'name', 'short_name', 'organization_type', 'status',
            'inn', 'kpp', 'ogrn', 'legal_address', 'actual_address',
            'phone', 'email', 'website', 'description', 'notes'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите название организации'
            }),
            'short_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Краткое название (необязательно)'
            }),
            'organization_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
            'inn': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'ИНН (10 или 12 цифр)'
            }),
            'kpp': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'КПП (9 цифр)'
            }),
            'ogrn': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'ОГРН (13 или 15 цифр)'
            }),
            'legal_address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Юридический адрес'
            }),
            'actual_address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Фактический адрес'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Телефон'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email'
            }),
            'website': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Веб-сайт'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Описание организации'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Примечания'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Добавляем CSS классы для всех полей
        for field_name, field in self.fields.items():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'


class EmployeeForm(forms.ModelForm):
    """Форма для создания и редактирования сотрудника"""
    
    class Meta:
        model = Employee
        fields = [
            'first_name', 'last_name', 'middle_name', 'employee_type', 'status',
            'organization', 'position', 'department', 'phone', 'email',
            'work_phone', 'work_email', 'birth_date', 'photo',
            'passport_series', 'passport_number', 'passport_issued_by', 'passport_issue_date',
            'skills', 'experience_years', 'education', 'notes'
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Имя'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Фамилия'
            }),
            'middle_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Отчество'
            }),
            'employee_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
            'organization': forms.Select(attrs={
                'class': 'form-select'
            }),
            'position': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Должность'
            }),
            'department': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Подразделение'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Личный телефон'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Личный email'
            }),
            'work_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Рабочий телефон'
            }),
            'work_email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Рабочий email'
            }),
            'birth_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'photo': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'passport_series': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Серия паспорта'
            }),
            'passport_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Номер паспорта'
            }),
            'passport_issued_by': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Кем выдан паспорт'
            }),
            'passport_issue_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'skills': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Навыки и компетенции'
            }),
            'experience_years': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Опыт работы (лет)'
            }),
            'education': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Образование'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Примечания'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Добавляем CSS классы для всех полей
        for field_name, field in self.fields.items():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'


class OrganizationDocumentForm(forms.ModelForm):
    """Форма для создания и редактирования документа организации"""
    
    class Meta:
        model = OrganizationDocument
        fields = [
            'document_type', 'title', 'number', 'issue_date', 
            'expiry_date', 'file', 'notes'
        ]
        widgets = {
            'document_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Название документа'
            }),
            'number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Номер документа'
            }),
            'issue_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'expiry_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.xls,.xlsx'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Примечания'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Добавляем CSS классы для всех полей
        for field_name, field in self.fields.items():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'
    
    def clean_file(self):
        """Валидация файла"""
        file = self.cleaned_data.get('file')
        if file:
            # Проверяем расширение файла
            allowed_extensions = ['.pdf', '.doc', '.docx', '.xls', '.xlsx']
            file_extension = file.name.lower()
            
            if not any(file_extension.endswith(ext) for ext in allowed_extensions):
                raise forms.ValidationError(
                    'Разрешены только файлы PDF, Word (.doc, .docx) и Excel (.xls, .xlsx)'
                )
            
            # Проверяем размер файла (максимум 10 МБ)
            if file.size > 10 * 1024 * 1024:
                raise forms.ValidationError('Размер файла не должен превышать 10 МБ')
        
        return file


class EmployeeDocumentForm(forms.ModelForm):
    """Форма для создания и редактирования документа сотрудника"""
    
    class Meta:
        model = EmployeeDocument
        fields = [
            'document_type', 'title', 'number', 'issue_date', 
            'expiry_date', 'file', 'notes'
        ]
        widgets = {
            'document_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Название документа'
            }),
            'number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Номер документа'
            }),
            'issue_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'expiry_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.xls,.xlsx,.jpg,.jpeg,.png,.gif'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Примечания'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Добавляем CSS классы для всех полей
        for field_name, field in self.fields.items():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'
    
    def clean_file(self):
        """Валидация файла"""
        file = self.cleaned_data.get('file')
        if file:
            # Проверяем расширение файла
            allowed_extensions = ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.jpg', '.jpeg', '.png', '.gif']
            file_extension = file.name.lower()
            
            if not any(file_extension.endswith(ext) for ext in allowed_extensions):
                raise forms.ValidationError(
                    'Разрешены только файлы PDF, Word (.doc, .docx), Excel (.xls, .xlsx) и изображения (.jpg, .jpeg, .png, .gif)'
                )
            
            # Проверяем размер файла (максимум 10 МБ)
            if file.size > 10 * 1024 * 1024:
                raise forms.ValidationError('Размер файла не должен превышать 10 МБ')
        
        return file


class OrganizationContactForm(forms.ModelForm):
    """Форма для создания и редактирования контакта организации"""
    
    class Meta:
        model = OrganizationContact
        fields = ['employee', 'is_primary', 'position', 'notes']
        widgets = {
            'employee': forms.Select(attrs={
                'class': 'form-select'
            }),
            'is_primary': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'position': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Должность в организации'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Примечания'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Добавляем CSS классы для всех полей
        for field_name, field in self.fields.items():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control' 


class ProjectParticipationForm(forms.ModelForm):
    """Форма для создания и редактирования участия сотрудника в проекте"""
    
    class Meta:
        model = ProjectParticipation
        fields = [
            'smr_project', 'role', 'start_date', 'end_date', 'is_active', 'notes'
        ]
        widgets = {
            'smr_project': forms.Select(attrs={
                'class': 'form-select'
            }),
            'role': forms.Select(attrs={
                'class': 'form-select'
            }),
            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'end_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Примечания об участии в проекте'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Добавляем CSS классы для всех полей
        for field_name, field in self.fields.items():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'


class OrganizationProjectParticipationForm(forms.ModelForm):
    """Форма для создания и редактирования участия организации в проекте"""
    
    class Meta:
        model = OrganizationProjectParticipation
        fields = [
            'smr_project', 'role', 'contract_number', 'contract_date', 
            'contract_amount', 'start_date', 'end_date', 'is_active', 'notes'
        ]
        widgets = {
            'smr_project': forms.Select(attrs={
                'class': 'form-select'
            }),
            'role': forms.Select(attrs={
                'class': 'form-select'
            }),
            'contract_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Номер договора'
            }),
            'contract_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'contract_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Сумма договора',
                'step': '0.01'
            }),
            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'end_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Примечания об участии организации в проекте'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        self.organization = kwargs.pop('organization', None)
        super().__init__(*args, **kwargs)
        
        # Если передана организация, фильтруем доступные проекты
        if self.organization:
            # Получаем проекты, в которых организация уже участвует
            existing_projects = OrganizationProjectParticipation.objects.filter(
                organization=self.organization
            ).values_list('smr_project_id', flat=True)
            
            # Исключаем эти проекты из выбора
            if existing_projects:
                self.fields['smr_project'].queryset = self.fields['smr_project'].queryset.exclude(
                    id__in=existing_projects
                )
        
        # Добавляем CSS классы для всех полей
        for field_name, field in self.fields.items():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'
    
    def clean(self):
        cleaned_data = super().clean()
        smr_project = cleaned_data.get('smr_project')
        organization = self.organization
        
        if smr_project and organization:
            # Проверяем, не существует ли уже участие этой организации в данном проекте
            existing_participation = OrganizationProjectParticipation.objects.filter(
                organization=organization,
                smr_project=smr_project
            ).first()
            
            if existing_participation:
                raise forms.ValidationError(
                    f'Организация {organization.name} уже участвует в проекте {smr_project.name}'
                )
        
        return cleaned_data 