from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Client, Project, Service, Employee, ProjectAssignment,
    Timesheet, Invoice, Product, ProductImage,
    Quotation, QuotationLineItem, Ticket, TicketComment,
    TicketAttachment,BlogCategory, BlogPost, BlogImage, BlogComment
)

# ---------------------------
# Product Image Inline
# ---------------------------
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3
    fields = ('image', 'alt_text', 'is_primary', 'sort_order')
    # No need to specify fk_name – Django auto-detects it

# ---------------------------
# Product Admin
# ---------------------------
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('sku', 'name', 'unit_price', 'stock_quantity', 'is_active')
    list_filter = ('product_type', 'is_active')
    search_fields = ('sku', 'name')
    inlines = [ProductImageInline]

# ---------------------------
# Product Image Admin (optional standalone)
# ---------------------------
@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'is_primary', 'sort_order', 'uploaded_at')
    list_filter = ('is_primary', 'product')
    search_fields = ('product__name', 'alt_text')

# ---------------------------
# Other Models (minimal)
# ---------------------------
@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_person', 'email', 'phone')
    search_fields = ('name', 'email')

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'client', 'status', 'start_date', 'end_date')
    list_filter = ('status', 'client')
    search_fields = ('name', 'client__name')

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'service_type', 'is_active')
    list_filter = ('service_type', 'is_active')

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'is_available')
    list_filter = ('is_available',)

@admin.register(Quotation)
class QuotationAdmin(admin.ModelAdmin):
    list_display = ('quotation_number', 'client', 'status', 'total_amount', 'issue_date')
    list_filter = ('status', 'issue_date')
    search_fields = ('quotation_number', 'client__name')

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('ticket_number', 'title', 'client', 'status', 'priority', 'assigned_to')
    list_filter = ('status', 'priority', 'category')
    search_fields = ('ticket_number', 'title', 'client__name')

# Register remaining models as simple admin if needed
admin.site.register(ProjectAssignment)
admin.site.register(Timesheet)
admin.site.register(Invoice)
admin.site.register(QuotationLineItem)
admin.site.register(TicketComment)
admin.site.register(TicketAttachment)

class BlogImageInline(admin.TabularInline):
    model = BlogPost.gallery_images.through
    extra = 3
    fields = ('blogimage', 'blogimage_preview')
    readonly_fields = ('blogimage_preview',)

    def blogimage_preview(self, obj):
        if obj.blogimage and obj.blogimage.image:
            return format_html('<img src="{}" width="100" height="100" style="object-fit:cover;"/>', obj.blogimage.image.url)
        return "No image"
    blogimage_preview.short_description = "Preview"


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'post_count', 'created_at')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)

    def post_count(self, obj):
        return obj.posts.filter(status='PUBLISHED').count()
    post_count.short_description = "Published Posts"


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'status', 'published_at', 'views', 'is_featured', 'featured_preview')
    list_filter = ('status', 'category', 'published_at', 'is_featured')
    search_fields = ('title', 'content', 'excerpt')
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'published_at'
    readonly_fields = ('views', 'featured_preview')
    inlines = [BlogImageInline]
    
    fieldsets = (
        ('Content', {
            'fields': ('title', 'slug', 'excerpt', 'content', 'featured_image', 'featured_preview')
        }),
        ('Categories & Authors', {
            'fields': ('category', 'author', 'status')
        }),
        ('Publishing', {
            'fields': ('published_at', 'is_featured')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
        ('Analytics', {
            'fields': ('views',),
            'classes': ('collapse',)
        })
    )

    def featured_preview(self, obj):
        if obj.featured_image:
            return format_html('<img src="{}" width="200" height="120" style="object-fit:cover;border-radius:5px;"/>', obj.featured_image.url)
        return "No image"
    featured_preview.short_description = "Featured Image Preview"


@admin.register(BlogImage)
class BlogImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'image_preview', 'alt_text', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('alt_text', 'caption')

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="80" height="80" style="object-fit:cover;border-radius:5px;"/>', obj.image.url)
        return "No image"
    image_preview.short_description = "Preview"


@admin.register(BlogComment)
class BlogCommentAdmin(admin.ModelAdmin):
    list_display = ('name', 'post', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('name', 'email', 'comment')
    actions = ['approve_comments', 'delete_comments']

    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True)
    approve_comments.short_description = "Approve selected comments"

    def delete_comments(self, request, queryset):
        queryset.delete()
    delete_comments.short_description = "Delete selected comments"