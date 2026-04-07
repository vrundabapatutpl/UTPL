from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from decimal import Decimal

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')
        return self.create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('staff', 'Staff'),
    )
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='staff')
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    def __str__(self):
        return self.email

class Customer(models.Model):
    company_name = models.CharField(max_length=255)
    address = models.TextField()
    state = models.CharField(max_length=100) # For GST routing
    gst_number = models.CharField(max_length=15)
    phone_number = models.CharField(max_length=20)
    email_address = models.EmailField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_customers')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.company_name

class Item(models.Model):
    item_description = models.CharField(max_length=500)
    hsn_code = models.CharField(max_length=20)
    default_unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    default_gst_rate = models.DecimalField(max_digits=5, decimal_places=2)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_items')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.item_description

class Document(models.Model):
    TYPE_CHOICES = (
        ('invoice', 'Invoice'),
        ('challan', 'Delivery Challan'),
        ('quotation', 'Quotation'),
    )
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('final', 'Final'),
    )
    TRANSACTION_CHOICES = (
        ('intra', 'Intra-State (CGST+SGST)'),
        ('inter', 'Inter-State (IGST)'),
    )
    document_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    document_number = models.CharField(max_length=100, unique=True, blank=True, null=True)
    document_date = models.DateField(default=timezone.now)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='documents')
    currency = models.CharField(max_length=10, default='INR')
    exchange_rate = models.DecimalField(max_digits=10, decimal_places=4, default=Decimal('1.0000'))
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_CHOICES, default='intra')
    pf_charges = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    custom_field_1 = models.CharField(max_length=255, blank=True, null=True, verbose_name="Number of Boxes/Details")
    custom_field_2 = models.CharField(max_length=255, blank=True, null=True, verbose_name="Tracking Number")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_documents')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    total_net_value = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    total_cgst = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    total_sgst = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    total_igst = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    total_invoice_value = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return f"{self.get_document_type_display()} - {self.document_number}"

class DocumentLineItem(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='line_items')
    item = models.ForeignKey(Item, on_delete=models.SET_NULL, null=True, blank=True)
    item_description = models.CharField(max_length=500)
    hsn_code = models.CharField(max_length=20)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    net_value = models.DecimalField(max_digits=12, decimal_places=2)
    gst_rate = models.DecimalField(max_digits=5, decimal_places=2)
    cgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    sgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    igst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    line_total = models.DecimalField(max_digits=12, decimal_places=2)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order']

class DocumentNumberSeries(models.Model):
    document_type = models.CharField(max_length=20, choices=Document.TYPE_CHOICES)
    prefix = models.CharField(max_length=20)
    financial_year = models.CharField(max_length=20, help_text="e.g. 2025-26")
    current_sequence = models.PositiveIntegerField(default=0)
    padding_digits = models.PositiveIntegerField(default=3)
    format_template = models.CharField(max_length=50, help_text="e.g. {prefix}/{fy}/{seq}")
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    class Meta:
        unique_together = ('document_type', 'financial_year')

class AuditLog(models.Model):
    ACTION_CHOICES = (
        ('create', 'Create'),
        ('edit', 'Edit'),
        ('delete', 'Delete'),
        ('login', 'Login'),
    )
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action_type = models.CharField(max_length=20, choices=ACTION_CHOICES)
    resource_type = models.CharField(max_length=50) # document, customer, item, auth
    resource_id = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)

    class Meta:
        ordering = ['-timestamp']
