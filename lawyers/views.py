from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.core.mail import send_mail
from django.conf import settings
import logging

from .models import Contract, ContractDocument, Correspondence, Claim, LegalDocument, LegalCase, SupplementaryAgreement
from .forms import ContractForm, ContractDocumentForm, CorrespondenceForm, ClaimForm, LegalDocumentForm, LegalCaseForm, SupplementaryAgreementForm

# Настройка логирования
logger = logging.getLogger(__name__)

# ============================================================================
# CONTRACT VIEWS
# ============================================================================

class ContractListView(LoginRequiredMixin, ListView):
    """Список договоров с фильтрацией и поиском"""
    model = Contract
    template_name = 'lawyers/contract_list.html'
    context_object_name = 'contracts'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Contract.objects.select_related('smr', 'created_by').all()
        
        # Фильтрация по СМР
        smr_filter = self.request.GET.get('smr')
        if smr_filter:
            queryset = queryset.filter(smr_id=smr_filter)
        
        # Поиск
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(contract_number__icontains=search_query) |
                Q(title__icontains=search_query) |
                Q(counterparty__icontains=search_query) |
                Q(counterparty_inn__icontains=search_query)
            )
        
        # Фильтрация по статусу
        status_filter = self.request.GET.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from production.models import СМР
        
        context['smr_projects'] = СМР.objects.all()
        context['status_choices'] = Contract._meta.get_field('status').choices
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_smr'] = self.request.GET.get('smr', '')
        context['selected_status'] = self.request.GET.get('status', '')
        return context


class ContractDetailView(LoginRequiredMixin, DetailView):
    """Детальная информация о договоре"""
    model = Contract
    template_name = 'lawyers/contract_detail.html'
    context_object_name = 'contract'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['documents'] = self.object.documents.all()
        context['supplementary_agreements'] = self.object.supplementary_agreements.all().order_by('-effective_date')
        return context


class ContractCreateView(LoginRequiredMixin, CreateView):
    """Создание нового договора"""
    model = Contract
    form_class = ContractForm
    template_name = 'lawyers/contract_form.html'
    success_url = reverse_lazy('lawyers:contract-list')
    
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} создал договор {form.instance.contract_number}')
        
        # Если загружен файл, логируем это
        if form.instance.contract_file:
            logger.info(f'К договору {form.instance.contract_number} загружен файл: {form.instance.contract_file.name}')
        
        messages.success(self.request, f'Договор "{form.instance.title}" успешно создан')
        return response


class ContractUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование договора"""
    model = Contract
    form_class = ContractForm
    template_name = 'lawyers/contract_form.html'
    success_url = reverse_lazy('lawyers:contract-list')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} отредактировал договор {form.instance.contract_number}')
        
        # Если загружен новый файл, логируем это
        if form.instance.contract_file:
            logger.info(f'К договору {form.instance.contract_number} загружен новый файл: {form.instance.contract_file.name}')
        
        messages.success(self.request, f'Договор "{form.instance.title}" успешно обновлен')
        return response


class ContractDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление договора"""
    model = Contract
    template_name = 'lawyers/contract_confirm_delete.html'
    success_url = reverse_lazy('lawyers:contract-list')
    
    def delete(self, request, *args, **kwargs):
        contract = self.get_object()
        
        # Логирование
        logger.info(f'Пользователь {request.user.username} удалил договор {contract.contract_number}')
        
        messages.success(request, f'Договор "{contract.title}" успешно удален')
        return super().delete(request, *args, **kwargs)


# ============================================================================
# CONTRACT DOCUMENT VIEWS
# ============================================================================

class ContractDocumentListView(LoginRequiredMixin, ListView):
    """Список документов договоров"""
    model = ContractDocument
    template_name = 'lawyers/contract_document_list.html'
    context_object_name = 'documents'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = ContractDocument.objects.select_related('contract', 'smr').all()
        
        # Фильтрация по СМР
        smr_filter = self.request.GET.get('smr')
        if smr_filter:
            queryset = queryset.filter(smr_id=smr_filter)
        
        # Фильтрация по типу документа
        doc_type_filter = self.request.GET.get('document_type')
        if doc_type_filter:
            queryset = queryset.filter(document_type=doc_type_filter)
        
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from production.models import СМР
        
        context['smr_projects'] = СМР.objects.all()
        context['document_type_choices'] = ContractDocument._meta.get_field('document_type').choices
        context['selected_smr'] = self.request.GET.get('smr', '')
        context['selected_doc_type'] = self.request.GET.get('document_type', '')
        return context


class ContractDocumentDetailView(LoginRequiredMixin, DetailView):
    """Детальная информация о документе договора"""
    model = ContractDocument
    template_name = 'lawyers/contract_document_detail.html'
    context_object_name = 'document'


class ContractDocumentCreateView(LoginRequiredMixin, CreateView):
    """Создание нового документа договора"""
    model = ContractDocument
    form_class = ContractDocumentForm
    template_name = 'lawyers/contract_document_form.html'
    success_url = reverse_lazy('lawyers:contract-document-list')
    
    def get_initial(self):
        """Получаем начальные данные для формы"""
        initial = super().get_initial()
        contract_pk = self.kwargs.get('contract_pk')
        if contract_pk:
            try:
                contract = Contract.objects.get(pk=contract_pk)
                initial['contract'] = contract
                
                # Автоматически заполняем поле СМР из договора
                if contract.smr:
                    initial['smr'] = contract.smr
                    logger.info(f'Поле СМР предзаполнено значением: {contract.smr}')
                
            except Contract.DoesNotExist:
                pass
        return initial
    
    def get_context_data(self, **kwargs):
        """Добавляем контракт в контекст"""
        context = super().get_context_data(**kwargs)
        contract_pk = self.kwargs.get('contract_pk')
        if contract_pk:
            try:
                contract = Contract.objects.get(pk=contract_pk)
                context['contract'] = contract
            except Contract.DoesNotExist:
                pass
        return context
    
    def get_form_kwargs(self):
        """Передаем contract_pk в форму"""
        kwargs = super().get_form_kwargs()
        contract_pk = self.kwargs.get('contract_pk')
        if contract_pk:
            kwargs['contract_pk'] = contract_pk
        return kwargs
    
    def form_valid(self, form):
        """Автоматически привязываем документ к контракту и устанавливаем СМР"""
        contract_pk = self.kwargs.get('contract_pk')
        if contract_pk:
            try:
                contract = Contract.objects.get(pk=contract_pk)
                form.instance.contract = contract
                
                # Автоматически устанавливаем СМР из договора
                if contract.smr:
                    form.instance.smr = contract.smr
                    logger.info(f'СМР автоматически установлен из договора: {contract.smr}')
                
            except Contract.DoesNotExist:
                pass
        
        form.instance.uploaded_by = self.request.user
        
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} создал документ договора {form.instance.title}')
        
        messages.success(self.request, f'Документ "{form.instance.title}" успешно создан')
        return response
    
    def get_success_url(self):
        """Определяем URL для перенаправления после успешного создания"""
        contract_pk = self.kwargs.get('contract_pk')
        if contract_pk:
            return reverse_lazy('lawyers:contract-detail', kwargs={'pk': contract_pk})
        return reverse_lazy('lawyers:contract-document-list')


class ContractDocumentUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование документа договора"""
    model = ContractDocument
    form_class = ContractDocumentForm
    template_name = 'lawyers/contract_document_form.html'
    success_url = reverse_lazy('lawyers:contract-document-list')
    
    def get_initial(self):
        """Получаем начальные данные для формы"""
        initial = super().get_initial()
        
        # Автоматически заполняем поле СМР из договора документа
        if self.object.contract and self.object.contract.smr:
            initial['smr'] = self.object.contract.smr
            logger.info(f'Поле СМР предзаполнено значением из договора: {self.object.contract.smr}')
        
        return initial
    
    def form_valid(self, form):
        """Автоматически устанавливаем СМР из договора при обновлении"""
        # Автоматически устанавливаем СМР из договора документа
        if form.instance.contract and form.instance.contract.smr:
            form.instance.smr = form.instance.contract.smr
            logger.info(f'СМР автоматически обновлен из договора: {form.instance.contract.smr}')
        
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} отредактировал документ договора {form.instance.title}')
        
        messages.success(self.request, f'Документ "{form.instance.title}" успешно обновлен')
        return response


class ContractDocumentDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление документа договора"""
    model = ContractDocument
    template_name = 'lawyers/contract_document_confirm_delete.html'
    success_url = reverse_lazy('lawyers:contract-document-list')
    
    def delete(self, request, *args, **kwargs):
        document = self.get_object()
        
        # Логирование
        logger.info(f'Пользователь {request.user.username} удалил документ договора {document.title}')
        
        messages.success(request, f'Документ "{document.title}" успешно удален')
        return super().delete(request, *args, **kwargs)


# ============================================================================
# CORRESPONDENCE VIEWS
# ============================================================================

class CorrespondenceListView(LoginRequiredMixin, ListView):
    """Список переписки"""
    model = Correspondence
    template_name = 'lawyers/correspondence_list.html'
    context_object_name = 'correspondence'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Correspondence.objects.select_related('smr', 'created_by').all()
        
        # Фильтрация по СМР
        smr_filter = self.request.GET.get('smr')
        if smr_filter:
            queryset = queryset.filter(smr_id=smr_filter)
        
        # Фильтрация по статусу
        status_filter = self.request.GET.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Поиск
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(subject__icontains=search_query) |
                Q(counterparty__icontains=search_query) |
                Q(content__icontains=search_query)
            )
        
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from production.models import СМР
        
        context['smr_projects'] = СМР.objects.all()
        context['status_choices'] = Correspondence._meta.get_field('status').choices
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_smr'] = self.request.GET.get('smr', '')
        context['selected_status'] = self.request.GET.get('status', '')
        return context


class CorrespondenceDetailView(LoginRequiredMixin, DetailView):
    """Детальная информация о переписке"""
    model = Correspondence
    template_name = 'lawyers/correspondence_detail.html'
    context_object_name = 'correspondence'


class CorrespondenceCreateView(LoginRequiredMixin, CreateView):
    """Создание новой переписки"""
    model = Correspondence
    form_class = CorrespondenceForm
    template_name = 'lawyers/correspondence_form.html'
    success_url = reverse_lazy('lawyers:correspondence-list')
    
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} создал переписку {form.instance.subject}')
        
        messages.success(self.request, f'Переписка "{form.instance.subject}" успешно создана')
        return response


class CorrespondenceUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование переписки"""
    model = Correspondence
    form_class = CorrespondenceForm
    template_name = 'lawyers/correspondence_form.html'
    success_url = reverse_lazy('lawyers:correspondence-list')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} отредактировал переписку {form.instance.subject}')
        
        messages.success(self.request, f'Переписка "{form.instance.subject}" успешно обновлена')
        return response


class CorrespondenceDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление переписки"""
    model = Correspondence
    template_name = 'lawyers/correspondence_confirm_delete.html'
    success_url = reverse_lazy('lawyers:correspondence-list')
    
    def delete(self, request, *args, **kwargs):
        correspondence = self.get_object()
        
        # Логирование
        logger.info(f'Пользователь {request.user.username} удалил переписку {correspondence.subject}')
        
        messages.success(request, f'Переписка "{correspondence.subject}" успешно удалена')
        return super().delete(request, *args, **kwargs)


# ============================================================================
# CLAIM VIEWS
# ============================================================================

class ClaimListView(LoginRequiredMixin, ListView):
    """Список претензий"""
    model = Claim
    template_name = 'lawyers/claim_list.html'
    context_object_name = 'claims'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Claim.objects.select_related('smr', 'created_by').all()
        
        # Фильтрация по СМР
        smr_filter = self.request.GET.get('smr')
        if smr_filter:
            queryset = queryset.filter(smr_id=smr_filter)
        
        # Фильтрация по статусу
        status_filter = self.request.GET.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Поиск
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(counterparty__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from production.models import СМР
        
        context['smr_projects'] = СМР.objects.all()
        context['status_choices'] = Claim._meta.get_field('status').choices
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_smr'] = self.request.GET.get('smr', '')
        context['selected_status'] = self.request.GET.get('status', '')
        return context


class ClaimDetailView(LoginRequiredMixin, DetailView):
    """Детальная информация о претензии"""
    model = Claim
    template_name = 'lawyers/claim_detail.html'
    context_object_name = 'claim'


class ClaimCreateView(LoginRequiredMixin, CreateView):
    """Создание новой претензии"""
    model = Claim
    form_class = ClaimForm
    template_name = 'lawyers/claim_form.html'
    success_url = reverse_lazy('lawyers:claim-list')
    
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} создал претензию {form.instance.title}')
        
        # Отправка email уведомления
        try:
            self.send_claim_notification(form.instance)
        except Exception as e:
            logger.error(f'Ошибка отправки email уведомления: {e}')
        
        messages.success(self.request, f'Претензия "{form.instance.title}" успешно создана')
        return response
    
    def send_claim_notification(self, claim):
        """Отправка email уведомления о создании претензии"""
        subject = f'Создана новая претензия: {claim.title}'
        message = f"""
        Создана новая претензия:
        
        Название: {claim.title}
        Контрагент: {claim.counterparty}
        Сумма: {claim.amount} {claim.currency}
        Описание: {claim.description}
        Создана: {claim.created_at.strftime('%d.%m.%Y %H:%M')}
        
        Подробности: {self.request.build_absolute_uri(reverse_lazy('lawyers:claim-detail', kwargs={'pk': claim.pk}))}
        """
        
        # Отправка на email администратора (можно настроить в settings)
        admin_email = getattr(settings, 'ADMIN_EMAIL', 'admin@example.com')
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[admin_email],
            fail_silently=True
        )


class ClaimUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование претензии"""
    model = Claim
    form_class = ClaimForm
    template_name = 'lawyers/claim_form.html'
    success_url = reverse_lazy('lawyers:claim-list')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} отредактировал претензию {form.instance.title}')
        
        messages.success(self.request, f'Претензия "{form.instance.title}" успешно обновлена')
        return response


class ClaimDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление претензии"""
    model = Claim
    template_name = 'lawyers/claim_confirm_delete.html'
    success_url = reverse_lazy('lawyers:claim-list')
    
    def delete(self, request, *args, **kwargs):
        claim = self.get_object()
        
        # Логирование
        logger.info(f'Пользователь {request.user.username} удалил претензию {claim.title}')
        
        messages.success(request, f'Претензия "{claim.title}" успешно удалена')
        return super().delete(request, *args, **kwargs)


# ============================================================================
# LEGAL DOCUMENT VIEWS
# ============================================================================

class LegalDocumentListView(LoginRequiredMixin, ListView):
    """Список юридических документов"""
    model = LegalDocument
    template_name = 'lawyers/legal_document_list.html'
    context_object_name = 'documents'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = LegalDocument.objects.select_related('smr', 'created_by').filter(is_active=True)
        
        # Фильтрация по СМР
        smr_filter = self.request.GET.get('smr')
        if smr_filter:
            queryset = queryset.filter(smr_id=smr_filter)
        
        # Фильтрация по категории документа
        doc_category_filter = self.request.GET.get('category')
        if doc_category_filter:
            queryset = queryset.filter(category=doc_category_filter)
        
        # Фильтрация по типу (шаблон/документ)
        template_filter = self.request.GET.get('is_template')
        if template_filter:
            if template_filter == 'true':
                queryset = queryset.filter(is_template=True)
            elif template_filter == 'false':
                queryset = queryset.filter(is_template=False)
        
        # Поиск
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(tags__icontains=search_query)
            )
        
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from production.models import СМР
        
        context['smr_projects'] = СМР.objects.all()
        context['category_choices'] = LegalDocument._meta.get_field('category').choices
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_smr'] = self.request.GET.get('smr', '')
        context['selected_category'] = self.request.GET.get('category', '')
        context['selected_template'] = self.request.GET.get('is_template', '')
        return context


class LegalDocumentDetailView(LoginRequiredMixin, DetailView):
    """Детальная информация о юридическом документе"""
    model = LegalDocument
    template_name = 'lawyers/legal_document_detail.html'
    context_object_name = 'document'


class LegalDocumentCreateView(LoginRequiredMixin, CreateView):
    """Создание нового юридического документа"""
    model = LegalDocument
    form_class = LegalDocumentForm
    template_name = 'lawyers/legal_document_form.html'
    success_url = reverse_lazy('lawyers:legal-document-list')
    
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} создал юридический документ {form.instance.title}')
        
        messages.success(self.request, f'Документ "{form.instance.title}" успешно создан')
        return response


class LegalDocumentUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование юридического документа"""
    model = LegalDocument
    form_class = LegalDocumentForm
    template_name = 'lawyers/legal_document_form.html'
    success_url = reverse_lazy('lawyers:legal-document-list')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} отредактировал юридический документ {form.instance.title}')
        
        messages.success(self.request, f'Документ "{form.instance.title}" успешно обновлен')
        return response


class LegalDocumentDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление юридического документа"""
    model = LegalDocument
    template_name = 'lawyers/legal_document_confirm_delete.html'
    success_url = reverse_lazy('lawyers:legal-document-list')
    
    def delete(self, request, *args, **kwargs):
        document = self.get_object()
        
        # Логирование
        logger.info(f'Пользователь {request.user.username} удалил юридический документ {document.title}')
        
        messages.success(request, f'Документ "{document.title}" успешно удален')
        return super().delete(request, *args, **kwargs)


# ============================================================================
# LEGAL CASE VIEWS
# ============================================================================

class LegalCaseListView(LoginRequiredMixin, ListView):
    """Список юридических дел"""
    model = LegalCase
    template_name = 'lawyers/legal_case_list.html'
    context_object_name = 'cases'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = LegalCase.objects.select_related('smr', 'created_by').all()
        
        # Фильтрация по СМР
        smr_filter = self.request.GET.get('smr')
        if smr_filter:
            queryset = queryset.filter(smr_id=smr_filter)
        
        # Фильтрация по статусу
        status_filter = self.request.GET.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Поиск
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(case_number__icontains=search_query) |
                Q(title__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from production.models import СМР
        
        context['smr_projects'] = СМР.objects.all()
        context['status_choices'] = LegalCase._meta.get_field('status').choices
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_smr'] = self.request.GET.get('smr', '')
        context['selected_status'] = self.request.GET.get('status', '')
        return context


class LegalCaseDetailView(LoginRequiredMixin, DetailView):
    """Детальная информация о юридическом деле"""
    model = LegalCase
    template_name = 'lawyers/legal_case_detail.html'
    context_object_name = 'case'


class LegalCaseCreateView(LoginRequiredMixin, CreateView):
    """Создание нового юридического дела"""
    model = LegalCase
    form_class = LegalCaseForm
    template_name = 'lawyers/legal_case_form.html'
    success_url = reverse_lazy('lawyers:legal-case-list')
    
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} создал юридическое дело {form.instance.case_number}')
        
        messages.success(self.request, f'Дело "{form.instance.title}" успешно создано')
        return response


class LegalCaseUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование юридического дела"""
    model = LegalCase
    form_class = LegalCaseForm
    template_name = 'lawyers/legal_case_form.html'
    success_url = reverse_lazy('lawyers:legal-case-list')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} отредактировал юридическое дело {form.instance.case_number}')
        
        messages.success(self.request, f'Дело "{form.instance.title}" успешно обновлено')
        return response


class LegalCaseDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление юридического дела"""
    model = LegalCase
    template_name = 'lawyers/legal_case_confirm_delete.html'
    success_url = reverse_lazy('lawyers:legal-case-list')
    
    def delete(self, request, *args, **kwargs):
        case = self.get_object()
        
        # Логирование
        logger.info(f'Пользователь {request.user.username} удалил юридическое дело {case.case_number}')
        
        messages.success(request, f'Дело "{case.title}" успешно удалено')
        return super().delete(request, *args, **kwargs)


# ============================================================================
# SUPPLEMENTARY AGREEMENT VIEWS
# ============================================================================

class SupplementaryAgreementListView(LoginRequiredMixin, ListView):
    """Список дополнительных соглашений с фильтрацией и поиском"""
    model = SupplementaryAgreement
    template_name = 'lawyers/supplementary_agreement_list.html'
    context_object_name = 'agreements'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = SupplementaryAgreement.objects.select_related('contract', 'smr', 'created_by').all()
        
        # Фильтрация по договору
        contract_filter = self.request.GET.get('contract')
        if contract_filter:
            queryset = queryset.filter(contract_id=contract_filter)
        
        # Фильтрация по СМР
        smr_filter = self.request.GET.get('smr')
        if smr_filter:
            queryset = queryset.filter(smr_id=smr_filter)
        
        # Поиск
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(agreement_number__icontains=search_query) |
                Q(title__icontains=search_query) |
                Q(contract__contract_number__icontains=search_query) |
                Q(contract__title__icontains=search_query)
            )
        
        # Фильтрация по статусу
        status_filter = self.request.GET.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        return queryset.order_by('-effective_date', '-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from production.models import СМР
        
        context['contracts'] = Contract.objects.all()
        context['smr_projects'] = СМР.objects.all()
        context['status_choices'] = SupplementaryAgreement._meta.get_field('status').choices
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_contract'] = self.request.GET.get('contract', '')
        context['selected_smr'] = self.request.GET.get('smr', '')
        context['selected_status'] = self.request.GET.get('status', '')
        return context


class SupplementaryAgreementDetailView(LoginRequiredMixin, DetailView):
    """Детальная информация о дополнительном соглашении"""
    model = SupplementaryAgreement
    template_name = 'lawyers/supplementary_agreement_detail.html'
    context_object_name = 'agreement'


class SupplementaryAgreementCreateView(LoginRequiredMixin, CreateView):
    """Создание нового дополнительного соглашения"""
    model = SupplementaryAgreement
    form_class = SupplementaryAgreementForm
    template_name = 'lawyers/supplementary_agreement_form.html'
    success_url = reverse_lazy('lawyers:supplementary-agreement-list')
    
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} создал ДС {form.instance.agreement_number} к договору {form.instance.contract.contract_number}')
        
        # Если загружен файл, логируем это
        if form.instance.agreement_file:
            logger.info(f'К ДС {form.instance.agreement_number} загружен файл: {form.instance.agreement_file.name}')
        
        messages.success(self.request, f'Дополнительное соглашение "{form.instance.title}" успешно создано')
        return response


class SupplementaryAgreementUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование дополнительного соглашения"""
    model = SupplementaryAgreement
    form_class = SupplementaryAgreementForm
    template_name = 'lawyers/supplementary_agreement_form.html'
    success_url = reverse_lazy('lawyers:supplementary-agreement-list')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Логирование
        logger.info(f'Пользователь {self.request.user.username} отредактировал ДС {form.instance.agreement_number} к договору {form.instance.contract.contract_number}')
        
        # Если загружен новый файл, логируем это
        if form.instance.agreement_file:
            logger.info(f'К ДС {form.instance.agreement_number} загружен новый файл: {form.instance.agreement_file.name}')
        
        messages.success(self.request, f'Дополнительное соглашение "{form.instance.title}" успешно обновлено')
        return response


class SupplementaryAgreementDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление дополнительного соглашения"""
    model = SupplementaryAgreement
    template_name = 'lawyers/supplementary_agreement_confirm_delete.html'
    success_url = reverse_lazy('lawyers:supplementary-agreement-list')
    
    def delete(self, request, *args, **kwargs):
        agreement = self.get_object()
        agreement_number = agreement.agreement_number
        contract_number = agreement.contract.contract_number
        
        response = super().delete(request, *args, **kwargs)
        
        # Логирование
        logger.info(f'Пользователь {request.user.username} удалил ДС {agreement_number} к договору {contract_number}')
        
        messages.success(request, f'Дополнительное соглашение "{agreement_number}" успешно удалено')
        return response


# ============================================================================
# DASHBOARD VIEW
# ============================================================================

@login_required
def lawyers_dashboard(request):
    """Дашборд юридического отдела"""
    # Статистика
    total_contracts = Contract.objects.count()
    active_contracts = Contract.objects.filter(status='active').count()
    total_claims = Claim.objects.count()
    open_claims = Claim.objects.filter(status__in=['draft', 'sent', 'received', 'in_progress']).count()
    total_cases = LegalCase.objects.count()
    open_cases = LegalCase.objects.filter(status__in=['open', 'in_progress']).count()
    total_correspondence = Correspondence.objects.count()
    new_correspondence = Correspondence.objects.filter(status='new').count()
    
    # Последние записи
    recent_contracts = Contract.objects.select_related('smr').order_by('-created_at')[:5]
    recent_claims = Claim.objects.select_related('smr').order_by('-created_at')[:5]
    recent_cases = LegalCase.objects.select_related('smr').order_by('-created_at')[:5]
    
    context = {
        'total_contracts': total_contracts,
        'active_contracts': active_contracts,
        'total_claims': total_claims,
        'open_claims': open_claims,
        'total_cases': total_cases,
        'open_cases': open_cases,
        'total_correspondence': total_correspondence,
        'new_correspondence': new_correspondence,
        'recent_contracts': recent_contracts,
        'recent_claims': recent_claims,
        'recent_cases': recent_cases,
        'title': 'Юридический отдел'
    }
    return render(request, 'lawyers/dashboard.html', context)
