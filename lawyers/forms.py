import logging
from django import forms
from .models import Contract, ContractDocument, Correspondence, Claim, LegalDocument, LegalCase, SupplementaryAgreement
from production.models import СМР

logger = logging.getLogger(__name__)

class ContractForm(forms.ModelForm):
    """Форма для создания/редактирования договора"""
    
    class Meta:
        model = Contract
        fields = [
            'title', 'contract_type', 'contract_number', 'counterparty', 
            'counterparty_inn', 'counterparty_kpp', 'start_date', 'end_date', 
            'amount', 'currency', 'tax_rate', 'status', 'description', 'terms', 'notes', 
            'contract_file', 'smr'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название договора'}),
            'contract_type': forms.Select(attrs={'class': 'form-control'}),
            'contract_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите номер договора'}),
            'counterparty': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название контрагента'}),
            'counterparty_inn': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите ИНН'}),
            'counterparty_kpp': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите КПП'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'currency': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'RUB, USD, EUR и т.д.'}),
            'tax_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '20.00', 'min': '0', 'max': '100'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание договора'}),
            'terms': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Условия договора'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Примечания к договору'}),
            'contract_file': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.doc,.docx,.jpg,.jpeg,.png'}),
            'smr': forms.Select(attrs={'class': 'form-control'}),
        }


class ContractDocumentForm(forms.ModelForm):
    """Форма для создания/редактирования документа договора"""
    
    def __init__(self, *args, **kwargs):
        contract_pk = kwargs.pop('contract_pk', None)
        instance = kwargs.get('instance', None)
        super().__init__(*args, **kwargs)
        
        logger.info(f'Инициализация формы ContractDocumentForm. contract_pk: {contract_pk}, instance: {instance}')
        
        # Если указан contract_pk, скрываем поле contract и устанавливаем начальное значение
        if contract_pk:
            self.fields['contract'].widget = forms.HiddenInput()
            self.fields['contract'].initial = contract_pk
            # Также делаем поле обязательным, так как оно скрыто
            self.fields['contract'].required = True
            logger.info(f'Поле contract скрыто и установлено начальное значение: {contract_pk}')
            
            # Автоматически заполняем поле СМР из договора
            try:
                from .models import Contract
                contract = Contract.objects.get(pk=contract_pk)
                if contract.smr:
                    self.fields['smr'].initial = contract.smr
                    # Делаем поле СМР только для чтения, так как оно автоматически заполнено
                    self.fields['smr'].widget.attrs['readonly'] = 'readonly'
                    self.fields['smr'].widget.attrs['class'] = 'form-control bg-light'
                    # Добавляем подсказку
                    self.fields['smr'].help_text = f'Автоматически заполнено из договора: {contract.smr}'
                    logger.info(f'Поле СМР автоматически заполнено значением: {contract.smr}')
            except Contract.DoesNotExist:
                logger.warning(f'Договор с pk={contract_pk} не найден')
            except Exception as e:
                logger.error(f'Ошибка при получении СМР договора: {e}')
        
        # Если редактируем существующий документ и у него есть СМР из договора
        elif instance and instance.contract and instance.contract.smr:
            # Делаем поле СМР только для чтения, так как оно автоматически заполнено
            self.fields['smr'].widget.attrs['readonly'] = 'readonly'
            self.fields['smr'].widget.attrs['class'] = 'form-control bg-light'
            # Добавляем подсказку
            self.fields['smr'].help_text = f'Автоматически заполнено из договора: {instance.contract.smr}'
            logger.info(f'Поле СМР установлено только для чтения для существующего документа: {instance.contract.smr}')
        
        # Делаем обязательными важные поля
        self.fields['title'].required = True
        self.fields['document_type'].required = True
        self.fields['file'].required = True
        
        logger.info(f'Обязательные поля установлены: title={self.fields["title"].required}, document_type={self.fields["document_type"].required}, file={self.fields["file"].required}')
    
    def clean(self):
        """Дополнительная валидация формы"""
        cleaned_data = super().clean()
        logger.info(f'Валидация формы ContractDocumentForm. Данные: {cleaned_data}')
        logger.info(f'Файлы: {self.files}')
        logger.info(f'POST данные: {self.data}')
        
        # Проверяем, что файл загружен
        if not cleaned_data.get('file'):
            logger.error('Файл документа не загружен')
            # Проверяем, есть ли файл в self.files
            if not self.files.get('file'):
                logger.error('Файл отсутствует в self.files')
            raise forms.ValidationError('Файл документа обязателен для загрузки')
        
        # Проверяем, что договор выбран
        if not cleaned_data.get('contract'):
            logger.error('Договор не выбран')
            raise forms.ValidationError('Договор должен быть выбран')
        
        logger.info('Валидация формы прошла успешно')
        return cleaned_data
    
    class Meta:
        model = ContractDocument
        fields = ['contract', 'document_type', 'title', 'file', 'version', 'smr']
        widgets = {
            'contract': forms.Select(attrs={'class': 'form-control'}),
            'document_type': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название документа'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'version': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '1.0'}),
            'smr': forms.Select(attrs={'class': 'form-control'}),
        }


class CorrespondenceForm(forms.ModelForm):
    """Форма для создания/редактирования переписки"""
    
    class Meta:
        model = Correspondence
        fields = [
            'subject', 'correspondence_type', 'counterparty', 'contract', 
            'direction', 'date_received', 'priority', 'content', 
            'attachments', 'status', 'smr'
        ]
        widgets = {
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите тему переписки'}),
            'correspondence_type': forms.Select(attrs={'class': 'form-control'}),
            'counterparty': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название контрагента'}),
            'contract': forms.Select(attrs={'class': 'form-control'}),
            'direction': forms.Select(attrs={'class': 'form-control'}),
            'date_received': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Содержание переписки'}),
            'attachments': forms.FileInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'smr': forms.Select(attrs={'class': 'form-control'}),
        }


class ClaimForm(forms.ModelForm):
    """Форма для создания/редактирования претензии"""
    
    class Meta:
        model = Claim
        fields = [
            'title', 'claim_type', 'contract', 'counterparty', 'claim_date', 
            'due_date', 'amount', 'currency', 'tax_rate', 'description', 'requirements', 
            'evidence', 'status', 'response', 'response_date', 'smr'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название претензии'}),
            'claim_type': forms.Select(attrs={'class': 'form-control'}),
            'contract': forms.Select(attrs={'class': 'form-control'}),
            'counterparty': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название контрагента'}),
            'claim_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'currency': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'RUB, USD, EUR и т.д.'}),
            'tax_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '20.00', 'min': '0', 'max': '100'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание претензии'}),
            'requirements': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Требования'}),
            'evidence': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Обоснование'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'response': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ответ на претензию'}),
            'response_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'smr': forms.Select(attrs={'class': 'form-control'}),
        }


class LegalDocumentForm(forms.ModelForm):
    """Форма для создания/редактирования юридического документа"""
    
    class Meta:
        model = LegalDocument
        fields = [
            'title', 'category', 'description', 'file', 'version', 
            'is_active', 'is_template', 'tags', 'smr'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название документа'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание документа'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'version': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '1.0'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_template': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'tags': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Разделяйте теги запятыми'}),
            'smr': forms.Select(attrs={'class': 'form-control'}),
        }


class LegalCaseForm(forms.ModelForm):
    """Форма для создания/редактирования юридического дела"""
    
    class Meta:
        model = LegalCase
        fields = [
            'title', 'case_type', 'case_number', 'counterparty', 'contract', 
            'claim', 'start_date', 'end_date', 'description', 'status', 
            'court', 'judge', 'result', 'notes', 'smr'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название дела'}),
            'case_type': forms.Select(attrs={'class': 'form-control'}),
            'case_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите номер дела'}),
            'counterparty': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название контрагента'}),
            'contract': forms.Select(attrs={'class': 'form-control'}),
            'claim': forms.Select(attrs={'class': 'form-control'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание дела'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'court': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название суда/инстанции'}),
            'judge': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите ФИО судьи'}),
            'result': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Результат дела'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Примечания'}),
            'smr': forms.Select(attrs={'class': 'form-control'}),
        }


class SupplementaryAgreementForm(forms.ModelForm):
    """Форма для создания/редактирования дополнительного соглашения"""
    
    class Meta:
        model = SupplementaryAgreement
        fields = [
            'contract', 'agreement_number', 'title', 'effective_date', 'expiration_date',
            'changes_description', 'changes_summary', 'amount_change', 'new_total_amount',
            'agreement_file', 'status', 'smr'
        ]
        widgets = {
            'contract': forms.Select(attrs={'class': 'form-control'}),
            'agreement_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите номер ДС'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Краткое описание изменений'}),
            'effective_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expiration_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'changes_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Подробное описание изменений в договоре'}),
            'changes_summary': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Краткое резюме основных изменений'}),
            'amount_change': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'new_total_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'agreement_file': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.doc,.docx,.jpg,.jpeg,.png'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'smr': forms.Select(attrs={'class': 'form-control'}),
        }
