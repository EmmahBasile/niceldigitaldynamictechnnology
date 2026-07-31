from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from django.urls import reverse_lazy
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q

from .models import (
    Client, Project, Product, Quotation, QuotationLineItem,
    Ticket, TicketComment, Employee, Service, BlogPost, BlogCategory, BlogComment
)
from .forms import (
    ClientForm, ProjectForm, ProductForm,
    QuotationForm, QuotationLineItemFormSet,
    TicketForm, TicketCommentForm
)

# ---------- PUBLIC PAGE VIEWS ----------
def home(request):
    return render(request, 'technology/index.html')

def about(request):
    return render(request, 'technology/about.html')

def services(request):
    return render(request, 'technology/services.html')

def portfolio(request):
    return render(request, 'technology/portfolio.html')

def team(request):
    return render(request, 'technology/team.html')

def contact(request):
    return render(request, 'technology/contact.html')

def contact_submit(request):
    if request.method == 'POST':
        # Process contact form
        messages.success(request, "Your message has been sent successfully!")
        return redirect('technology:contact')
    return redirect('technology:contact')

def feature(request):
    return render(request, 'technology/feature.html')

def testimonial(request):
    return render(request, 'technology/testimonial.html')

def quote(request):
    return render(request, 'technology/quote.html')

def service_detail(request, slug):
    # Simple view for service detail pages
    return render(request, 'technology/service_detail.html', {'slug': slug})

# ---------- MANAGEMENT VIEWS ----------
class StaffRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_staff:
            messages.error(request, "You do not have permission to access this page.")
            return redirect('technology:home')
        return super().dispatch(request, *args, **kwargs)

# Client CRUD Views
class ClientListView(StaffRequiredMixin, ListView):
    model = Client
    template_name = 'technology/clients/list.html'
    context_object_name = 'clients'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.GET.get('q')
        if search:
            queryset = queryset.filter(name__icontains=search)
        return queryset

class ClientDetailView(StaffRequiredMixin, DetailView):
    model = Client
    template_name = 'technology/clients/detail.html'
    context_object_name = 'client'

class ClientCreateView(StaffRequiredMixin, CreateView):
    model = Client
    form_class = ClientForm
    template_name = 'technology/clients/form.html'
    success_url = reverse_lazy('technology:client_list')

class ClientUpdateView(StaffRequiredMixin, UpdateView):
    model = Client
    form_class = ClientForm
    template_name = 'technology/clients/form.html'
    success_url = reverse_lazy('technology:client_list')

class ClientDeleteView(StaffRequiredMixin, DeleteView):
    model = Client
    template_name = 'technology/clients/confirm_delete.html'
    success_url = reverse_lazy('technology:client_list')

# Project CRUD Views
class ProjectListView(StaffRequiredMixin, ListView):
    model = Project
    template_name = 'technology/projects/list.html'
    context_object_name = 'projects'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.GET.get('q')
        if search:
            queryset = queryset.filter(name__icontains=search)
        client_id = self.request.GET.get('client')
        if client_id:
            queryset = queryset.filter(client_id=client_id)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['client_list'] = Client.objects.all()
        return context

class ProjectDetailView(StaffRequiredMixin, DetailView):
    model = Project
    template_name = 'technology/projects/detail.html'
    context_object_name = 'project'

class ProjectCreateView(StaffRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'technology/projects/form.html'
    success_url = reverse_lazy('technology:project_list')

class ProjectUpdateView(StaffRequiredMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = 'technology/projects/form.html'
    success_url = reverse_lazy('technology:project_list')

class ProjectDeleteView(StaffRequiredMixin, DeleteView):
    model = Project
    template_name = 'technology/projects/confirm_delete.html'
    success_url = reverse_lazy('technology:project_list')

# Product CRUD Views
class ProductListView(StaffRequiredMixin, ListView):
    model = Product
    template_name = 'technology/products/list.html'
    context_object_name = 'products'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset().filter(is_active=True)
        search = self.request.GET.get('q')
        if search:
            queryset = queryset.filter(name__icontains=search) | queryset.filter(sku__icontains=search)
        return queryset

class ProductDetailView(StaffRequiredMixin, DetailView):
    model = Product
    template_name = 'technology/products/detail.html'
    context_object_name = 'product'

class ProductCreateView(StaffRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'technology/products/form.html'
    success_url = reverse_lazy('technology:product_list')

class ProductUpdateView(StaffRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'technology/products/form.html'
    success_url = reverse_lazy('technology:product_list')

class ProductDeleteView(StaffRequiredMixin, DeleteView):
    model = Product
    template_name = 'technology/products/confirm_delete.html'
    success_url = reverse_lazy('technology:product_list')

# Quotation CRUD Views
class QuotationListView(StaffRequiredMixin, ListView):
    model = Quotation
    template_name = 'technology/quotations/list.html'
    context_object_name = 'quotations'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset

class QuotationDetailView(StaffRequiredMixin, DetailView):
    model = Quotation
    template_name = 'technology/quotations/detail.html'
    context_object_name = 'quotation'

class QuotationCreateView(StaffRequiredMixin, CreateView):
    model = Quotation
    form_class = QuotationForm
    template_name = 'technology/quotations/form.html'
    success_url = reverse_lazy('technology:quotation_list')

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['formset'] = QuotationLineItemFormSet(self.request.POST)
        else:
            data['formset'] = QuotationLineItemFormSet()
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        with transaction.atomic():
            self.object = form.save()
            if formset.is_valid():
                formset.instance = self.object
                formset.save()
            else:
                return self.form_invalid(form)
        return super().form_valid(form)

class QuotationUpdateView(StaffRequiredMixin, UpdateView):
    model = Quotation
    form_class = QuotationForm
    template_name = 'technology/quotations/form.html'
    success_url = reverse_lazy('technology:quotation_list')

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['formset'] = QuotationLineItemFormSet(self.request.POST, instance=self.object)
        else:
            data['formset'] = QuotationLineItemFormSet(instance=self.object)
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        with transaction.atomic():
            self.object = form.save()
            if formset.is_valid():
                formset.instance = self.object
                formset.save()
            else:
                return self.form_invalid(form)
        return super().form_valid(form)

class QuotationDeleteView(StaffRequiredMixin, DeleteView):
    model = Quotation
    template_name = 'technology/quotations/confirm_delete.html'
    success_url = reverse_lazy('technology:quotation_list')

# Ticket CRUD Views
class TicketListView(StaffRequiredMixin, ListView):
    model = Ticket
    template_name = 'technology/tickets/list.html'
    context_object_name = 'tickets'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        priority = self.request.GET.get('priority')
        if priority:
            queryset = queryset.filter(priority=priority)
        return queryset

class TicketDetailView(StaffRequiredMixin, DetailView):
    model = Ticket
    template_name = 'technology/tickets/detail.html'
    context_object_name = 'ticket'

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        data['comment_form'] = TicketCommentForm()
        return data

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = TicketCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.ticket = self.object
            try:
                employee = request.user.employee_profile
                comment.author_employee = employee            
            except Employee.DoesNotExist:
                messages.error(request, "You are not linked to an employee profile.")
                return redirect('technology:ticket_detail', pk=self.object.pk)
            comment.save()
            messages.success(request, "Comment added successfully.")
            if 'resolve' in request.POST:
                self.object.status = 'RESOLVED'
                self.object.resolved_at = timezone.now()
                self.object.save()
        else:
            messages.error(request, "Please correct the comment form.")
        return redirect('technology:ticket_detail', pk=self.object.pk)

class TicketCreateView(StaffRequiredMixin, CreateView):
    model = Ticket
    form_class = TicketForm
    template_name = 'technology/tickets/form.html'
    success_url = reverse_lazy('technology:ticket_list')

    def form_valid(self, form):
        try:
            employee = self.request.user.employee_profile
            form.instance.reported_by_employee = employee
        except Employee.DoesNotExist:
            pass
        response = super().form_valid(form)
        comment_text = form.cleaned_data.get('comment')
        if comment_text:
            try:
                employee = self.request.user.employee_profile
                TicketComment.objects.create(
                    ticket=self.object,
                    author_employee=employee,
                    message=comment_text,
                    is_internal=False
                )
            except Employee.DoesNotExist:
                pass
        return response

class TicketUpdateView(StaffRequiredMixin, UpdateView):
    model = Ticket
    form_class = TicketForm
    template_name = 'technology/tickets/form.html'
    success_url = reverse_lazy('technology:ticket_list')

class TicketDeleteView(StaffRequiredMixin, DeleteView):
    model = Ticket
    template_name = 'technology/tickets/confirm_delete.html'
    success_url = reverse_lazy('technology:ticket_list')



# ---------- HOME VIEW ----------
def home(request):
    """Homepage view."""
    # Get latest 3 blog posts with images
    blog_posts = BlogPost.objects.filter(status='PUBLISHED')[:3]
    
    # Get featured posts
    featured_posts = BlogPost.objects.filter(status='PUBLISHED', is_featured=True)[:2]
    
    context = {
        'blog_posts': blog_posts,
        'featured_posts': featured_posts,
    }
    return render(request, 'technology/index.html', context)


# ---------- BLOG VIEWS ----------
def blog(request):
    """Blog page showing all published posts."""
    posts_list = BlogPost.objects.filter(status='PUBLISHED')
    
    # Category filter
    category = request.GET.get('category')
    if category:
        posts_list = posts_list.filter(category__slug=category)
    
    # Search filter
    search = request.GET.get('q')
    if search:
        posts_list = posts_list.filter(
            Q(title__icontains=search) | 
            Q(content__icontains=search) |
            Q(excerpt__icontains=search)
        )
    
    # Get featured posts for top of page
    featured_posts = posts_list.filter(is_featured=True)[:2]
    
    # Pagination
    paginator = Paginator(posts_list, 6)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    # Sidebar data
    categories = BlogCategory.objects.filter(posts__status='PUBLISHED').distinct()
    recent_posts = BlogPost.objects.filter(status='PUBLISHED')[:5]
    
    context = {
        'posts': posts,
        'categories': categories,
        'recent_posts': recent_posts,
        'featured_posts': featured_posts,
        'current_category': category,
        'search_query': search,
    }
    return render(request, 'technology/blog.html', context)


def blog_detail(request, slug):
    """Blog post detail page."""
    post = get_object_or_404(BlogPost, slug=slug, status='PUBLISHED')
    
    # Increment view count
    post.views += 1
    post.save()
    
    # Get gallery images
    gallery_images = post.gallery_images.all()
    
    # Related posts (same category)
    related_posts = BlogPost.objects.filter(
        category=post.category, 
        status='PUBLISHED'
    ).exclude(id=post.id)[:3]
    
    # Recent posts for sidebar
    recent_posts = BlogPost.objects.filter(status='PUBLISHED').exclude(id=post.id)[:5]
    
    # Categories for sidebar
    categories = BlogCategory.objects.filter(posts__status='PUBLISHED').distinct()
    
    # Comments
    comments = post.comments.filter(is_approved=True)
    
    context = {
        'post': post,
        'gallery_images': gallery_images,
        'related_posts': related_posts,
        'recent_posts': recent_posts,
        'categories': categories,
        'comments': comments,
    }
    return render(request, 'technology/blog_detail.html', context)


def blog_comment(request, slug):
    """Handle blog comment submission."""
    if request.method == 'POST':
        post = get_object_or_404(BlogPost, slug=slug)
        name = request.POST.get('name')
        email = request.POST.get('email')
        website = request.POST.get('website', '')
        comment_text = request.POST.get('comment')
        
        if name and email and comment_text:
            comment = BlogComment.objects.create(
                post=post,
                name=name,
                email=email,
                website=website,
                comment=comment_text,
                is_approved=False
            )
            messages.success(request, "Your comment has been submitted and is awaiting approval.")
        else:
            messages.error(request, "Please fill in all required fields.")
    return redirect('technology:blog_detail', slug=slug)


def blog_category(request, slug):
    """Blog posts filtered by category."""
    category = get_object_or_404(BlogCategory, slug=slug)
    posts_list = BlogPost.objects.filter(category=category, status='PUBLISHED')
    
    paginator = Paginator(posts_list, 6)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    categories = BlogCategory.objects.filter(posts__status='PUBLISHED').distinct()
    recent_posts = BlogPost.objects.filter(status='PUBLISHED')[:5]
    
    context = {
        'posts': posts,
        'categories': categories,
        'recent_posts': recent_posts,
        'current_category': category,
    }
    return render(request, 'technology/blog_category.html', context)    