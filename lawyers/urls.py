from django.urls import path
from . import views

app_name = 'lawyers'

urlpatterns = [
    # Дашборд
    path('', views.lawyers_dashboard, name='dashboard'),
    
    # ============================================================================
    # CONTRACT URLS
    # ============================================================================
    path('contracts/', views.ContractListView.as_view(), name='contract-list'),
    path('contracts/create/', views.ContractCreateView.as_view(), name='contract-create'),
    path('contracts/<int:pk>/', views.ContractDetailView.as_view(), name='contract-detail'),
    path('contracts/<int:pk>/edit/', views.ContractUpdateView.as_view(), name='contract-edit'),
    path('contracts/<int:pk>/delete/', views.ContractDeleteView.as_view(), name='contract-delete'),
    
    # ============================================================================
    # SUPPLEMENTARY AGREEMENT URLS
    # ============================================================================
    path('supplementary-agreements/', views.SupplementaryAgreementListView.as_view(), name='supplementary-agreement-list'),
    path('supplementary-agreements/create/', views.SupplementaryAgreementCreateView.as_view(), name='supplementary-agreement-create'),
    path('supplementary-agreements/<int:pk>/', views.SupplementaryAgreementDetailView.as_view(), name='supplementary-agreement-detail'),
    path('supplementary-agreements/<int:pk>/edit/', views.SupplementaryAgreementUpdateView.as_view(), name='supplementary-agreement-edit'),
    path('supplementary-agreements/<int:pk>/delete/', views.SupplementaryAgreementDeleteView.as_view(), name='supplementary-agreement-delete'),
    
    # ============================================================================
    # CONTRACT DOCUMENT URLS
    # ============================================================================
    path('contract-documents/', views.ContractDocumentListView.as_view(), name='contract-document-list'),
    path('contract-documents/create/', views.ContractDocumentCreateView.as_view(), name='contract-document-create'),
    path('contracts/<int:contract_pk>/documents/create/', views.ContractDocumentCreateView.as_view(), name='contract-document-create-for-contract'),
    path('contract-documents/<int:pk>/', views.ContractDocumentDetailView.as_view(), name='contract-document-detail'),
    path('contract-documents/<int:pk>/edit/', views.ContractDocumentUpdateView.as_view(), name='contract-document-edit'),
    path('contract-documents/<int:pk>/delete/', views.ContractDocumentDeleteView.as_view(), name='contract-document-delete'),
    
    # ============================================================================
    # CORRESPONDENCE URLS
    # ============================================================================
    path('correspondence/', views.CorrespondenceListView.as_view(), name='correspondence-list'),
    path('correspondence/create/', views.CorrespondenceCreateView.as_view(), name='correspondence-create'),
    path('correspondence/<int:pk>/', views.CorrespondenceDetailView.as_view(), name='correspondence-detail'),
    path('correspondence/<int:pk>/edit/', views.CorrespondenceUpdateView.as_view(), name='correspondence-edit'),
    path('correspondence/<int:pk>/delete/', views.CorrespondenceDeleteView.as_view(), name='correspondence-delete'),
    
    # ============================================================================
    # CLAIM URLS
    # ============================================================================
    path('claims/', views.ClaimListView.as_view(), name='claim-list'),
    path('claims/create/', views.ClaimCreateView.as_view(), name='claim-create'),
    path('claims/<int:pk>/', views.ClaimDetailView.as_view(), name='claim-detail'),
    path('claims/<int:pk>/edit/', views.ClaimUpdateView.as_view(), name='claim-edit'),
    path('claims/<int:pk>/delete/', views.ClaimDeleteView.as_view(), name='claim-delete'),
    
    # ============================================================================
    # LEGAL DOCUMENT URLS
    # ============================================================================
    path('documents/', views.LegalDocumentListView.as_view(), name='legal-document-list'),
    path('documents/create/', views.LegalDocumentCreateView.as_view(), name='legal-document-create'),
    path('documents/<int:pk>/', views.LegalDocumentDetailView.as_view(), name='legal-document-detail'),
    path('documents/<int:pk>/edit/', views.LegalDocumentUpdateView.as_view(), name='legal-document-edit'),
    path('documents/<int:pk>/delete/', views.LegalDocumentDeleteView.as_view(), name='legal-document-delete'),
    
    # ============================================================================
    # LEGAL CASE URLS
    # ============================================================================
    path('cases/', views.LegalCaseListView.as_view(), name='legal-case-list'),
    path('cases/create/', views.LegalCaseCreateView.as_view(), name='legal-case-create'),
    path('cases/<int:pk>/', views.LegalCaseDetailView.as_view(), name='legal-case-detail'),
    path('cases/<int:pk>/edit/', views.LegalCaseUpdateView.as_view(), name='legal-case-edit'),
    path('cases/<int:pk>/delete/', views.LegalCaseDeleteView.as_view(), name='legal-case-delete'),
] 