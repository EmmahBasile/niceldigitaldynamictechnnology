from django.contrib import admin
from .models import (
    Client, Project, Service, Employee, ProjectAssignment,
    Timesheet, Invoice, Product, ProductImage,
    Quotation, QuotationLineItem, Ticket, TicketComment,
    TicketAttachment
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