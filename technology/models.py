from django.db import models
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator,FileExtensionValidator
from decimal import Decimal
from imagekit.models import ImageSpecField
from imagekit.processors import ResizeToFill
from django.core.exceptions import ValidationError
User = get_user_model()


class Client(models.Model):
    """Client or company that orders services."""
    name = models.CharField(max_length=255)
    contact_person = models.CharField(max_length=255, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Service(models.Model):
    """Type of service offered (web development or infrastructure)."""
    SERVICE_TYPES = (
        ('WEB', 'Web Development'),
        ('INFRA', 'IT Infrastructure'),
    )

    name = models.CharField(max_length=100)
    service_type = models.CharField(max_length=10, choices=SERVICE_TYPES)
    description = models.TextField(blank=True)
    default_hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.get_service_type_display()} - {self.name}"

    class Meta:
        ordering = ['service_type', 'name']


class Project(models.Model):
    """A project delivered for a client under a specific service."""
    STATUS_CHOICES = (
        ('PLANNING', 'Planning'),
        ('ACTIVE', 'Active'),
        ('ON_HOLD', 'On Hold'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    )

    name = models.CharField(max_length=255)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='projects')
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name='projects')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PLANNING')
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def is_active(self):
        return self.status == 'ACTIVE'

    class Meta:
        ordering = ['-created_at']


class Employee(models.Model):
    """Staff member working on projects."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employee_profile')
    # If you don't use Django's User, you can replace with:
    # name = models.CharField(max_length=255)
    # email = models.EmailField(unique=True)
    role = models.CharField(max_length=100, blank=True)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_available = models.BooleanField(default=True)
    hire_date = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username

    class Meta:
        ordering = ['user__last_name', 'user__first_name']


class ProjectAssignment(models.Model):
    """Many-to-many relationship between employees and projects with extra info."""
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='assignments')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='assignments')
    role = models.CharField(max_length=100, blank=True)  # e.g., Developer, System Admin
    allocation_percent = models.PositiveIntegerField(default=100, help_text="Percentage of time allocated")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('project', 'employee', 'start_date')  # Avoid duplicate assignments
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.employee} on {self.project} ({self.role})"


class Timesheet(models.Model):
    """Daily work log for an employee on a project."""
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='timesheets')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='timesheets')
    date = models.DateField()
    hours = models.DecimalField(max_digits=5, decimal_places=2)
    description = models.TextField(blank=True)
    is_billable = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('employee', 'project', 'date')  # One entry per employee/project/day
        ordering = ['-date']

    def __str__(self):
        return f"{self.employee} - {self.project} - {self.date} ({self.hours}h)"


class Invoice(models.Model):
    """Invoice issued to a client, possibly per project."""
    STATUS_CHOICES = (
        ('DRAFT', 'Draft'),
        ('SENT', 'Sent'),
        ('PAID', 'Paid'),
        ('OVERDUE', 'Overdue'),
        ('CANCELLED', 'Cancelled'),
    )

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='invoices')
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True, related_name='invoices')
    invoice_number = models.CharField(max_length=50, unique=True)
    issue_date = models.DateField(default=timezone.now)
    due_date = models.DateField()
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Invoice #{self.invoice_number} - {self.client}"

    class Meta:
        ordering = ['-issue_date']




# ============================================================================
# 1. PRODUCT CATALOG
# ============================================================================

class Product(models.Model):
    """Products or services sold (hardware, software licenses, cloud resources, packaged services)."""
    PRODUCT_TYPES = (
        ('HW', 'Hardware'),
        ('SW', 'Software License'),
        ('CLOUD', 'Cloud / Hosting'),
        ('SERVICE', 'Managed / Professional Service'),
        ('OTHER', 'Other'),
    )

    sku = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    product_type = models.CharField(max_length=20, choices=PRODUCT_TYPES, default='OTHER')
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    cost_price = models.DecimalField(max_digits=12, decimal_places=2, default=0.00, blank=True, null=True)
    stock_quantity = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.sku} - {self.name}"

    @property
    def primary_image(self):
        """Return the primary image or the first available one."""
        primary = self.images.filter(is_primary=True).first()
        if primary:
            return primary
        return self.images.first()

    @property
    def primary_image_url(self):
        img = self.primary_image
        return img.image.url if img else None

    class Meta:
        ordering = ['name']


class ProductImage(models.Model):
    """Multiple images per product with gallery ordering."""
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name='images'
    )
    image = models.ImageField(
        upload_to='products/%Y/%m/%d/',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp', 'svg'])]
    )
    alt_text = models.CharField(max_length=255, blank=True, help_text="SEO/accessibility text")
    is_primary = models.BooleanField(
        default=False, 
        help_text="Check this for the default/cover image"
    )
    sort_order = models.PositiveIntegerField(default=0, help_text="Lower numbers appear first")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sort_order', 'uploaded_at']
        # Ensure only one primary image per product
        constraints = [
            models.UniqueConstraint(
                fields=['product'],
                condition=models.Q(is_primary=True),
                name='unique_primary_image_per_product'
            )
        ]

    def __str__(self):
        return f"Image for {self.product.name} ({self.sort_order})"

    def save(self, *args, **kwargs):
        # If this image is set as primary, unset any other primary images for the same product
        if self.is_primary:
            ProductImage.objects.filter(product=self.product, is_primary=True).exclude(pk=self.pk).update(is_primary=False)
        super().save(*args, **kwargs)


    # Thumbnail for listing pages (200x200 crop)
    thumbnail = ImageSpecField(
        source='image',
        processors=[ResizeToFill(200, 200)],
        format='WEBP',
        options={'quality': 80}
    )

    # Medium size for product detail page (600x600)
    medium = ImageSpecField(
        source='image',
        processors=[ResizeToFill(600, 600)],
        format='WEBP',
        options={'quality': 85}
    )
# ============================================================================
# 2. QUOTATION / ESTIMATE
# ============================================================================

class Quotation(models.Model):
    """Formal price estimate sent to a client before invoicing."""
    STATUS_CHOICES = (
        ('DRAFT', 'Draft'),
        ('SENT', 'Sent to Client'),
        ('REVISED', 'Revised'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
        ('EXPIRED', 'Expired'),
        ('CONVERTED', 'Converted to Invoice'),
    )

    # Core relations
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='quotations')
    project = models.ForeignKey(
        Project, on_delete=models.SET_NULL, null=True, blank=True, related_name='quotations'
    )
    converted_invoice = models.OneToOneField(
        Invoice, on_delete=models.SET_NULL, null=True, blank=True, related_name='quotation_source'
    )

    # Identification & dates
    quotation_number = models.CharField(max_length=50, unique=True)
    issue_date = models.DateField(default=timezone.now)
    valid_until = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')

    # Financials (denormalized for fast display)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00, help_text="Percentage")
    tax_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    discount_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)

    # Additional info
    terms_and_conditions = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Quotation #{self.quotation_number} - {self.client}"

    def recalculate_totals(self):
        """Calculate totals from related line items."""
        items = self.line_items.all()
        self.subtotal = sum(item.total_price for item in items)
        self.tax_amount = self.subtotal * (self.tax_rate / Decimal('100'))
        self.total_amount = self.subtotal + self.tax_amount - self.discount_amount
        self.save(update_fields=['subtotal', 'tax_amount', 'total_amount'])
        return self.total_amount

    class Meta:
        ordering = ['-issue_date']


class QuotationLineItem(models.Model):
    """Individual line within a quotation."""
    quotation = models.ForeignKey(Quotation, on_delete=models.CASCADE, related_name='line_items')
    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL, null=True, blank=True, related_name='quotation_lines'
    )
    description = models.CharField(max_length=255)  # Custom text if product is not used
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    total_price = models.DecimalField(max_digits=14, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        """Auto-calculate total price based on quantity, unit price, and discount."""
        if self.discount_percent > 0:
            discount_factor = Decimal('1') - (self.discount_percent / Decimal('100'))
            self.total_price = self.quantity * self.unit_price * discount_factor
        else:
            self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        # Trigger parent quotation recalculation
        self.quotation.recalculate_totals()

    def __str__(self):
        return f"{self.quotation.quotation_number} - {self.description}"

    class Meta:
        ordering = ['quotation', 'id']


# ============================================================================
# 3. TICKETING / SUPPORT SECTION
# ============================================================================

class Ticket(models.Model):
    """Support, incident, or service request ticket."""
    PRIORITY_CHOICES = (
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    )
    STATUS_CHOICES = (
        ('NEW', 'New'),
        ('OPEN', 'Open'),
        ('IN_PROGRESS', 'In Progress'),
        ('WAITING_CUSTOMER', 'Waiting on Customer'),
        ('WAITING_VENDOR', 'Waiting on Vendor'),
        ('RESOLVED', 'Resolved'),
        ('CLOSED', 'Closed'),
    )
    CATEGORY_CHOICES = (
        ('INCIDENT', 'Incident (Outage/Bug)'),
        ('SERVICE_REQUEST', 'Service Request (How-to/Assistance)'),
        ('CHANGE', 'Change Request'),
        ('PROBLEM', 'Problem (Root Cause)'),
    )

    # Relations
    client = models.ForeignKey(
        Client, on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets'
    )
    project = models.ForeignKey(
        Project, on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets'
    )
    assigned_to = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets'
    )
    reported_by_employee = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name='reported_tickets',
        help_text="Internal employee who reported/triaged the ticket"
    )

    # Core fields
    ticket_number = models.CharField(max_length=30, unique=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='MEDIUM')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='NEW')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='SERVICE_REQUEST')

    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    due_date = models.DateField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    # Optional SLA / metadata
    sla_breached = models.BooleanField(default=False)
    internal_notes = models.TextField(blank=True, help_text="Private staff notes")

    def __str__(self):
        return f"#{self.ticket_number} - {self.title[:50]}"

    def is_open(self):
        return self.status not in ['RESOLVED', 'CLOSED']

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'priority']),
            models.Index(fields=['client', 'status']),
        ]


class TicketComment(models.Model):
    """Communication log / replies on a ticket."""
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='comments')

    # Author can be an internal employee OR a client contact.
    # At least one must be provided.
    author_employee = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name='ticket_comments'
    )
    author_client = models.ForeignKey(
        Client, on_delete=models.SET_NULL, null=True, blank=True, related_name='ticket_comments'
    )

    message = models.TextField()
    is_internal = models.BooleanField(
        default=False,
        help_text="If True, only visible to staff; if False, visible to client"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        """Ensure at least one author type is set."""
        if not self.author_employee and not self.author_client:
            raise ValidationError("A comment must have either an employee or a client author.")

    def __str__(self):
        author = self.author_employee or self.author_client
        return f"Comment on {self.ticket} by {author}"

    class Meta:
        ordering = ['created_at']


class TicketAttachment(models.Model):
    """Files uploaded to tickets (optional extension)."""
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='ticket_attachments/%Y/%m/%d/')
    filename = models.CharField(max_length=255)
    uploaded_by_employee = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, blank=True
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.filename        