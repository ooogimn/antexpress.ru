from django import forms
from django.db.models import Q
from .models import СМР, Section, Subsection, WorkType, WorkSubtype, WorkOrder, MaterialRequest, MaterialConsumption, WorkProgress, ProjectMedia
from participants.models import Organization
from supply.models import TMC, Warehouse


class СМРForm(forms.ModelForm):
    """Форма для создания/редактирования СМР"""
    
    class Meta:
        model = СМР
        fields = ['name', 'description', 'address', 'start_date', 'end_date', 'status', 'manager']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название проекта'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание проекта'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Адрес объекта'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'manager': forms.Select(attrs={'class': 'form-control'}),
        }


class SectionForm(forms.ModelForm):
    """Форма для создания/редактирования раздела"""
    
    class Meta:
        model = Section
        fields = ['project', 'name', 'description', 'order']
        widgets = {
            'project': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название раздела'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание раздела'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }


class SubsectionForm(forms.ModelForm):
    """Форма для создания/редактирования подраздела"""
    
    class Meta:
        model = Subsection
        fields = ['section', 'name', 'description', 'order']
        widgets = {
            'section': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название подраздела'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание подраздела'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Определяем проект для фильтрации разделов
        project = None
        
        # Если передан раздел в initial_data
        if 'initial' in kwargs and 'section' in kwargs['initial']:
            section = kwargs['initial']['section']
            if section and section.project:
                project = section.project
        # Если редактируем существующий подраздел
        elif hasattr(self, 'instance') and self.instance.pk and self.instance.section:
            project = self.instance.section.project
        
        # Фильтруем разделы по проекту (если проект определен)
        if project:
            self.fields['section'].queryset = Section.objects.filter(project=project)
            # Если форма для создания и передан конкретный раздел, не блокируем его - даем выбор
            if 'initial' in kwargs and 'section' in kwargs['initial']:
                # Пользователь может выбрать любой раздел в этом проекте
                pass


class WorkTypeForm(forms.ModelForm):
    """Форма для создания/редактирования вида работ"""
    
    class Meta:
        model = WorkType
        fields = ['section', 'subsection', 'name', 'description', 'unit', 'order', 'axis_from', 'axis_to', 'elevation']
        widgets = {
            'section': forms.Select(attrs={'class': 'form-control'}),
            'subsection': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название вида работ'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание вида работ'}),
            'unit': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'шт, м², м³ и т.д.'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'axis_from': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'А-1', 'maxlength': '10'}),
            'axis_to': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Б-5', 'maxlength': '10'}),
            'elevation': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001', 'placeholder': '+2.500 или -1.200'}),
        }
    
    def __init__(self, *args, **kwargs):
        # Извлекаем контекст создания
        self.creation_context = kwargs.pop('creation_context', {})
        super().__init__(*args, **kwargs)
        
        # Фильтруем разделы, если передан проект в initial_data
        if 'initial' in kwargs and 'section' in kwargs['initial']:
            section = kwargs['initial']['section']
            if section and section.project:
                self.fields['section'].queryset = Section.objects.filter(project=section.project)
        
        # Логика работы с подразделами в зависимости от контекста
        if 'subsection' in self.creation_context:
            # Если создаем в контексте подраздела - скрываем поле раздела и подраздела
            subsection = self.creation_context['subsection']
            self.fields['section'].widget = forms.HiddenInput()
            self.fields['subsection'].widget = forms.HiddenInput()
            self.fields['section'].initial = subsection.section
            self.fields['subsection'].initial = subsection
        elif 'section' in self.creation_context:
            section = self.creation_context['section']
            # Если в разделе есть подразделы, требуем выбор подраздела
            if section.subsections.exists():
                self.fields['section'].widget = forms.HiddenInput()
                self.fields['section'].initial = section
                self.fields['subsection'].queryset = Subsection.objects.filter(section=section)
                self.fields['subsection'].required = True
                self.fields['subsection'].empty_label = "Выберите подраздел"
                self.fields['subsection'].help_text = f"В разделе '{section.name}' есть подразделы. Выберите конкретный подраздел."
            else:
                # Если в разделе нет подразделов - скрываем поле подраздела
                self.fields['section'].widget = forms.HiddenInput()
                self.fields['subsection'].widget = forms.HiddenInput()
                self.fields['section'].initial = section
        else:
            # Обычная логика для случаев без контекста
            if 'initial' in kwargs and 'subsection' in kwargs['initial']:
                subsection = kwargs['initial']['subsection']
                if subsection:
                    self.fields['subsection'].queryset = Subsection.objects.filter(section=subsection.section)
            else:
                self.fields['subsection'].queryset = Subsection.objects.none()
                
            # Делаем подраздел необязательным
            self.fields['subsection'].required = False
            self.fields['subsection'].empty_label = "Выберите подраздел (необязательно)"
    
    def clean_elevation(self):
        """Проверка формата отметки"""
        elevation = self.cleaned_data.get('elevation')
        if elevation is not None:
            # Проверяем, что значение не слишком большое
            if elevation > 9999.999 or elevation < -9999.999:
                raise forms.ValidationError('Отметка должна быть в пределах от -9999.999 до +9999.999')
        return elevation
    
    def clean(self):
        """Проверка логики полей"""
        cleaned_data = super().clean()
        axis_from = cleaned_data.get('axis_from')
        axis_to = cleaned_data.get('axis_to')
        
        # Если указана только одна ось, предлагаем заполнить вторую
        if axis_from and not axis_to:
            self.add_warning('axis_to', 'Рекомендуется указать конечную ось для полного описания')
        elif axis_to and not axis_from:
            self.add_warning('axis_from', 'Рекомендуется указать начальную ось для полного описания')
        
        return cleaned_data
    
    def add_warning(self, field, message):
        """Добавить предупреждение для поля"""
        if field not in self._errors:
            self._errors[field] = self.error_class()
        self._errors[field].append(message)


class WorkSubtypeForm(forms.ModelForm):
    """Форма для создания/редактирования подвида работ"""
    
    class Meta:
        model = WorkSubtype
        fields = ['work_type', 'name', 'description', 'unit', 'order']
        widgets = {
            'work_type': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название подвида работ'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание подвида работ'}),
            'unit': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'шт, м², м³ и т.д.'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Фильтруем виды работ, если передан вид работ в initial_data
        if 'initial' in kwargs and 'work_type' in kwargs['initial']:
            work_type = kwargs['initial']['work_type']
            if work_type:
                # Получаем проект через раздел или подраздел
                if work_type.section:
                    project = work_type.section.project
                elif work_type.subsection:
                    project = work_type.subsection.section.project
                else:
                    project = None
                
                if project:
                    # Фильтруем виды работ по проекту
                    self.fields['work_type'].queryset = WorkType.objects.filter(
                        Q(section__project=project) | Q(subsection__section__project=project)
                    )


class WorkOrderForm(forms.ModelForm):
    """Форма для создания/редактирования наряда на работу"""
    
    class Meta:
        model = WorkOrder
        fields = ['work_type', 'work_subtype', 'contractor', 'title', 'description', 'planned_start', 'planned_end', 'status']
        widgets = {
            'work_type': forms.Select(attrs={'class': 'form-control'}),
            'work_subtype': forms.Select(attrs={'class': 'form-control'}),
            'contractor': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название работы'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание работ'}),
            'planned_start': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'planned_end': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Фильтруем подвиды работ по выбранному виду работ
        if 'initial' in kwargs:
            if 'work_type' in kwargs['initial']:
                work_type = kwargs['initial']['work_type']
                if work_type:
                    self.fields['work_subtype'].queryset = WorkSubtype.objects.filter(work_type=work_type)
            elif 'work_subtype' in kwargs['initial']:
                work_subtype = kwargs['initial']['work_subtype']
                if work_subtype:
                    self.fields['work_type'].queryset = WorkType.objects.filter(pk=work_subtype.work_type.pk)
                    self.fields['work_subtype'].queryset = WorkSubtype.objects.filter(work_type=work_subtype.work_type)
        
        # Добавляем JavaScript для динамического обновления подвидов работ
        self.fields['work_type'].widget.attrs.update({
            'onchange': 'updateWorkSubtypes(this.value)',
            'class': 'form-control'
        })
        self.fields['work_subtype'].widget.attrs.update({
            'class': 'form-control'
        })


class MaterialRequestForm(forms.ModelForm):
    """Форма для создания заявки на материалы"""
    
    class Meta:
        model = MaterialRequest
        fields = ['work_order', 'material', 'quantity', 'warehouse', 'notes']
        widgets = {
            'work_order': forms.Select(attrs={'class': 'form-control'}),
            'material': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'warehouse': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Примечания'}),
        }


class MaterialRequestFromWorkOrderForm(forms.ModelForm):
    """Форма для создания заявки на материалы из наряда"""
    
    class Meta:
        model = MaterialRequest
        fields = ['material', 'quantity', 'warehouse', 'notes']
        widgets = {
            'material': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'warehouse': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Примечания'}),
        }


class MaterialConsumptionForm(forms.ModelForm):
    """Форма для учета расхода материалов"""
    
    class Meta:
        model = MaterialConsumption
        fields = ['work_type', 'material', 'quantity', 'notes']
        widgets = {
            'work_type': forms.Select(attrs={'class': 'form-control'}),
            'material': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Примечания'}),
        }


class WorkProgressForm(forms.ModelForm):
    """Форма для отчета о прогрессе работ"""
    
    class Meta:
        model = WorkProgress
        fields = ['work_order', 'progress_percent', 'description', 'photos']
        widgets = {
            'work_order': forms.Select(attrs={'class': 'form-control'}),
            'progress_percent': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '100'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание выполненной работы'}),
            'photos': forms.FileInput(attrs={'class': 'form-control'}),
        } 


class ProjectMediaForm(forms.ModelForm):
    """Форма для загрузки медиафайлов проекта"""
    
    class Meta:
        model = ProjectMedia
        fields = ['media_type', 'file', 'title', 'description', 'is_featured', 'order']
        widgets = {
            'media_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*,video/*'
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Название файла (необязательно)'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Описание файла (необязательно)'
            }),
            'is_featured': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Порядок отображения'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        self.project = kwargs.pop('project', None)
        super().__init__(*args, **kwargs)
        
        # Добавляем CSS классы для всех полей
        for field_name, field in self.fields.items():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'
    
    def clean_file(self):
        file = self.cleaned_data.get('file')
        media_type = self.cleaned_data.get('media_type')
        
        if file and media_type:
            # Проверяем тип файла
            if media_type == 'photo':
                # Проверяем, что это изображение
                if not file.content_type.startswith('image/'):
                    raise forms.ValidationError('Выбранный файл не является изображением')
            elif media_type == 'video':
                # Проверяем, что это видео
                if not file.content_type.startswith('video/'):
                    raise forms.ValidationError('Выбранный файл не является видео')
        
        return file 