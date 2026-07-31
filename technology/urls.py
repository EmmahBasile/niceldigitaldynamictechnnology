from django.urls import path
from . import views

app_name = 'technology'

urlpatterns = [
    # ---------- PUBLIC PAGES ----------
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('portfolio/', views.portfolio, name='portfolio'),
    path('team/', views.team, name='team'),
    path('contact/', views.contact, name='contact'),
    path('contact/submit/', views.contact_submit, name='contact_submit'),
    path('feature/', views.feature, name='feature'),
    path('testimonial/', views.testimonial, name='testimonial'),
    path('quote/', views.quote, name='quote'),
    path('services/<slug:slug>/', views.service_detail, name='service_detail'),

# ---------- BLOG URLs ----------
    path('blog/', views.blog, name='blog'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),
    path('blog/<slug:slug>/comment/', views.blog_comment, name='blog_comment'),
    path('blog/category/<slug:slug>/', views.blog_category, name='blog_category'),
    # ... other URLs ...
    
    # Service Details (Individual Pages)
    path('services/web-development/', views.service_detail, {'slug': 'web-development'}, name='service_detail'),
    path('services/it-infrastructure/', views.service_detail, {'slug': 'it-infrastructure'}, name='service_detail'),
    path('services/data-analytics/', views.service_detail, {'slug': 'data-analytics'}, name='service_detail'),
    path('services/cyber-security/', views.service_detail, {'slug': 'cyber-security'}, name='service_detail'),
    path('services/cloud-services/', views.service_detail, {'slug': 'cloud-services'}, name='service_detail'),
    path('services/mobile-apps/', views.service_detail, {'slug': 'mobile-apps'}, name='service_detail'),
    path('services/graphic-design/', views.service_detail, {'slug': 'graphic-design'}, name='service_detail'),
    path('services/photography/', views.service_detail, {'slug': 'photography'}, name='service_detail'),
    path('services/videography/', views.service_detail, {'slug': 'videography'}, name='service_detail'),
    

    # ---------- CLIENTS ----------
    path('clients/', views.ClientListView.as_view(), name='client_list'),
    path('clients/<int:pk>/', views.ClientDetailView.as_view(), name='client_detail'),
    path('clients/create/', views.ClientCreateView.as_view(), name='client_create'),
    path('clients/<int:pk>/edit/', views.ClientUpdateView.as_view(), name='client_update'),
    path('clients/<int:pk>/delete/', views.ClientDeleteView.as_view(), name='client_delete'),

    # ---------- PROJECTS ----------
    path('projects/', views.ProjectListView.as_view(), name='project_list'),
    path('projects/<int:pk>/', views.ProjectDetailView.as_view(), name='project_detail'),
    path('projects/create/', views.ProjectCreateView.as_view(), name='project_create'),
    path('projects/<int:pk>/edit/', views.ProjectUpdateView.as_view(), name='project_update'),
    path('projects/<int:pk>/delete/', views.ProjectDeleteView.as_view(), name='project_delete'),

    # ---------- PRODUCTS ----------
    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('products/<int:pk>/', views.ProductDetailView.as_view(), name='product_detail'),
    path('products/create/', views.ProductCreateView.as_view(), name='product_create'),
    path('products/<int:pk>/edit/', views.ProductUpdateView.as_view(), name='product_update'),
    path('products/<int:pk>/delete/', views.ProductDeleteView.as_view(), name='product_delete'),

    # ---------- QUOTATIONS ----------
    path('quotations/', views.QuotationListView.as_view(), name='quotation_list'),
    path('quotations/<int:pk>/', views.QuotationDetailView.as_view(), name='quotation_detail'),
    path('quotations/create/', views.QuotationCreateView.as_view(), name='quotation_create'),
    path('quotations/<int:pk>/edit/', views.QuotationUpdateView.as_view(), name='quotation_update'),
    path('quotations/<int:pk>/delete/', views.QuotationDeleteView.as_view(), name='quotation_delete'),

    # ---------- TICKETS ----------
    path('tickets/', views.TicketListView.as_view(), name='ticket_list'),
    path('tickets/<int:pk>/', views.TicketDetailView.as_view(), name='ticket_detail'),
    path('tickets/create/', views.TicketCreateView.as_view(), name='ticket_create'),
    path('tickets/<int:pk>/edit/', views.TicketUpdateView.as_view(), name='ticket_update'),
    path('tickets/<int:pk>/delete/', views.TicketDeleteView.as_view(), name='ticket_delete'),
]