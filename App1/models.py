from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from .Model_Manger import PyersManger
import uuid
from django.core.validators import MinLengthValidator
from django.contrib.auth.models import PermissionsMixin
import datetime
from django.db import models
from decimal import Decimal
from django.utils import timezone


# Create your models here.
class payres(AbstractBaseUser, PermissionsMixin):
    Name = models.CharField(max_length=50)
    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField(unique=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    user_type = models.CharField(max_length=20, default='platform_user')

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['Name', 'username']

    objects = PyersManger()

    def __str__(self):
        return self.email

class stores(models.Model):
    currencies = [
        ("AED", "AED"),
        ("SAR", "SAR"),
        ("KWD", "KWD"),
        ("QAR", "QAR"),
        ("BHD", "BHD"),
        ("OMR", "OMR"),
        ("JOD", "JOD"),
        ("SYP", "SYP"),
        ("LBP", "LBP"),
        ("IQD", "IQD"),
        ("EGP", "EGP"),
        ("DZD", "DZD"),
        ("MAD", "MAD"),
        ("TND", "TND"),
        ("SDG", "SDG"),
        ("LYD", "LYD"),
        ("MRU", "MRU"),
        ("EUR", "EUR"),
        ("USD", "USD")
    ]

    COLORS = [
    ("#ffffff", "White"),
    ("#000000", "Black"),
    ("#f44336", "Red"),
    ("#e91e63", "Pink"),
    ("#9c27b0", "Purple"),
    ("#673ab7", "Deep Purple"),
    ("#3f51b5", "Indigo"),
    ("#2196f3", "Blue"),
    ("#03a9f4", "Light Blue"),
    ("#00bcd4", "Cyan"),
    ("#009688", "Teal"),
    ("#4caf50", "Green"),
    ("#8bc34a", "Light Green"),
    ("#cddc39", "Lime"),
    ("#ffeb3b", "Yellow"),
    ("#ffc107", "Amber"),
    ("#ff9800", "Orange"),
    ("#ff5722", "Deep Orange"),
    ("#795548", "Brown"),
    ("#9e9e9e", "Gray"),
    ("#607d8b", "Blue Gray"),
    ("#f5f5f5", "Light Gray"),
    ("#1abc9c", "Turquoise"),
    ("#2ecc71", "Emerald"),
    ("#3498db", "Sky Blue"),
    ("#9b59b6", "Violet"),
    ("#34495e", "Dark Slate"),
    ("#16a085", "Dark Turquoise"),
    ("#27ae60", "Dark Green"),
    ("#2980b9", "Dark Blue"),
    ("#f39c12", "Golden Yellow"),
    ("#d35400", "Rust Orange"),
    ("#c0392b", "Dark Red"),
    ("#7f8c8d", "Ash Gray"),

    
    ("#ff1493", "Deep Pink"),
    ("#8a2be2", "Blue Violet"),
    ("#dda0dd", "Plum"),
    ("#00ff7f", "Spring Green"),
    ("#40e0d0", "Turquoise Blue"),
    ("#dc143c", "Crimson"),
    ("#ff4500", "Orange Red"),
    ("#adff2f", "Green Yellow"),
    ("#fffff0", "Ivory"),
    ("#f0e68c", "Khaki"),
    ("#708090", "Slate Gray"),
    ("#2f4f4f", "Dark Slate Gray"),
    ("#ff69b4", "Hot Pink"),
    ("#a52a2a", "Dark Brown"),
    ("#6a5acd", "Slate Blue"),
    ("#deb887", "Burlywood"),
    ("#b22222", "Firebrick"),
    ("#ffdead", "Navajo White"),
]

    FONT_CHOICES = [
    ("Arial", "Arial"),
    ("Verdana", "Verdana"),
    ("Helvetica", "Helvetica"),
    ("Times New Roman", "Times New Roman"),
    ("Georgia", "Georgia"),
    ("Courier New", "Courier New"),
    ("Tahoma", "Tahoma"),
    ("Trebuchet MS", "Trebuchet MS"),
    ("Comic Sans MS", "Comic Sans MS"),
    ("Impact", "Impact"),
    ("Lucida Console", "Lucida Console"),
    ("Roboto", "Roboto"),
    ("Open Sans", "Open Sans"),
    ("Lato", "Lato"),
    ("Poppins", "Poppins"),

    
    ("Montserrat", "Montserrat"),
    ("Raleway", "Raleway"),
    ("Oswald", "Oswald"),
    ("Ubuntu", "Ubuntu"),
    ("Noto Sans", "Noto Sans"),
    ("Merriweather", "Merriweather"),
    ("Fira Sans", "Fira Sans"),
    ("Source Sans Pro", "Source Sans Pro"),
    ("Quicksand", "Quicksand"),
    ("Playfair Display", "Playfair Display"),
    ("Inconsolata", "Inconsolata"),
    ("Pacifico", "Pacifico"),
    ("Nunito", "Nunito"),
    ("Cairo", "Cairo"),
    ("Amiri", "Amiri"),  
]

    id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True) 
    Store_Name = models.CharField(max_length=50)
    owner = models.ForeignKey(payres, on_delete=models.CASCADE, related_name='owner')
    slug = models.SlugField(unique=True)
    field = models.CharField(max_length=100, default='Electronics')
    logo = models.ImageField(upload_to="logos/",blank=True, null=True)
    phone = models.CharField(max_length=20)
    Market_Email = models.EmailField()
    Used_currency = models.CharField(max_length=5, choices=currencies, default='AED')
    theme_color = models.CharField(max_length=20, choices=COLORS, default='#ffffff')
    text_color = models.CharField(max_length=20, choices=COLORS, default='#000000')
    button_color = models.CharField(max_length=20, choices=COLORS, default='#2196f3')
    header_color = models.CharField(max_length=20, choices=COLORS, default='#3f51b5')
    footer_color = models.CharField(max_length=20, choices=COLORS, default='#607d8b')
    background_color = models.CharField(max_length=20, choices=COLORS, default='#f5f5f5')
    
    font_family = models.CharField(max_length=50, choices=FONT_CHOICES, default='Arial')
    logo_size = models.CharField(max_length=10, choices=[("small","Small"),("medium","Medium"),("large","Large")], default='medium')
    meta_title = models.CharField(max_length=60, blank=True, null=True, verbose_name="عنوان SEO")
    meta_description = models.CharField(max_length=160, blank=True, null=True, verbose_name="وصف SEO")
    keywords = models.TextField(blank=True, null=True, verbose_name="الكلمات المفتاحية")
    

    def __str__(self):
        return self.Store_Name

class Category(models.Model):
    store=models.ForeignKey(stores,on_delete=models.CASCADE,related_name='catigories',unique=False)
    name=models.CharField(max_length=100)
    slug=models.SlugField(unique=False,default='AA')
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='category_images/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
   
    def __str__(self):
        return self.name

class brands(models.Model):
    store=models.ForeignKey(stores,on_delete=models.CASCADE)
    name=models.CharField(max_length=100)
    img=models.ImageField(upload_to='brands_images/',blank=True,null=True)
    
    def __str__(self):
        return self.name

class Product(models.Model):
    store = models.ForeignKey(stores, on_delete=models.CASCADE, related_name='products')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')

    name = models.CharField(max_length=255)
    slug = models.SlugField()
    description = models.TextField(blank=True)
    short_description = models.CharField(max_length=300, blank=True)
    brand=models.ForeignKey(brands,on_delete=models.CASCADE,blank=True,null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    sku = models.CharField(max_length=100, unique=True)  
    stock_quantity = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    image = models.ImageField(upload_to='products/', null=True, blank=True)
    additional_images = models.JSONField(null=True, blank=True)  

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        
    def __str__(self):
        return self.name

class CustomerManager(BaseUserManager):
    def create_user(self, email, store, password=None, **extra_fields):
        if not email:
            raise ValueError("Email must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, store=store, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, store=None, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        return self.create_user(email, store, password, **extra_fields)

class Customer(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    name = models.CharField(max_length=100)
    store = models.ForeignKey('stores', on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    user_type = models.CharField(max_length=20, default='store_customer')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    groups = models.ManyToManyField(
        'auth.Group',
        related_name='customer_set',
        blank=True,
        help_text='The groups this user belongs to.'
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='customer_set',
        blank=True,
        help_text='Specific permissions for this user.'
    )

    objects = CustomerManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['store', 'name']
    
    def __str__(self):
        return self.email
    
    def has_perm(self, perm, obj=None):
        return self.is_superuser
    
    def has_module_perms(self, app_label):
        return self.is_superuser

class Order(models.Model):
    store = models.ForeignKey(stores, on_delete=models.CASCADE, related_name="orders")
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")
    order_number = models.CharField(max_length=20, unique=True, blank=True)  # رقم الطلب الفريد
    status = models.CharField(max_length=50, choices=[('pending', 'Pending'), ('shipped', 'Shipped'), ('delivered', 'Delivered'), ('cancelled', 'Cancelled')])
    payment_method = models.CharField(max_length=50)
    shipping_method = models.CharField(max_length=100)
    
    # حقول العنوان والشحن
    shipping_address = models.TextField(blank=True, null=True)
    shipping_city = models.CharField(max_length=100, blank=True, null=True)
    shipping_country = models.CharField(max_length=100, blank=True, null=True)
    
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # حقول للضيوف
    guest_email = models.EmailField(null=True, blank=True)
    guest_name = models.CharField(max_length=100, null=True, blank=True)
    guest_phone = models.CharField(max_length=20, null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['store', 'order_number']  #确保每个店铺内的订单号唯一
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            # إنشاء رقم طلب فريد للمتجر
            last_order = Order.objects.filter(store=self.store).order_by('-id').first()
            last_number = int(last_order.order_number.split('-')[1]) if last_order and last_order.order_number else 0
            self.order_number = f"{self.store.slug.upper()}-{last_number + 1:06d}"
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Order {self.order_number} - {self.store.Store_Name}"
    
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    def __str__(self):
        return f"{self.quantity} x {self.product.name if self.product else 'Unknown'}"

class Payment(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    method = models.CharField(max_length=50)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=50, choices=[('pending', 'Pending'), ('completed', 'Completed'), ('failed', 'Failed')])
    paid_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Payment for Order {self.order.id}"

class ProductReview(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True)
    rating = models.IntegerField()  
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Review for {self.product.name} by {self.customer.name if self.customer else 'Anonymous'}"

class StoreAnalytics(models.Model):
    store = models.OneToOneField(stores, on_delete=models.CASCADE, related_name='analytics')
    total_sales = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    total_orders = models.PositiveIntegerField(default=0)
    total_customers = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Analytics for {self.store.Store_Name}"

class Coupon(models.Model):
    store = models.ForeignKey(stores, on_delete=models.CASCADE, related_name='coupons')
    code = models.CharField(max_length=20, unique=True)
    discount_percent = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    
    def __str__(self):
        return f"{self.code} - {self.store.Store_Name}"

class Cart(models.Model):
    store = models.ForeignKey(stores, on_delete=models.CASCADE, related_name='carts')
    customer = models.ForeignKey(Customer, null=True, blank=True, on_delete=models.SET_NULL, related_name='carts')
    token = models.CharField(max_length=36, null=True, blank=True, unique=True)
    coupon = models.ForeignKey(Coupon, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('store', 'customer')
    
    def __str__(self):
        if self.customer:
            return f"Cart for {self.customer.name} - {self.store.Store_Name}"
        else:
            return f"Guest Cart ({self.token}) - {self.store.Store_Name}"
    def clear_cart(self):
      self.items.all().delete()
      if hasattr(self, 'coupon'):
        self.coupon = None
      self.save()
    
    def get_total_items(self):
        return sum(item.quantity for item in self.items.all())
    
    def get_subtotal(self):
        subtotal = Decimal('0')
        for item in self.items.all():
            if item.product and item.product.price:
                subtotal += Decimal(str(item.product.price)) * item.quantity
        return subtotal
    
    def get_discount(self):
        if self.coupon and self.coupon.is_active:
            now = timezone.now()
            if self.coupon.valid_from <= now <= self.coupon.valid_to:
                subtotal = self.get_subtotal()
                return subtotal * (Decimal(str(self.coupon.discount_percent)) / Decimal('100'))
        return Decimal('0')
    
    def get_total(self):
        subtotal = self.get_subtotal()
        discount = self.get_discount()
        return subtotal - discount
    
    def is_guest_cart(self):
        return self.customer is None and self.token is not None
    
    def add_product(self, product, quantity=1):
        """إضافة منتج إلى السلة"""
        if product.store != self.store:
            raise ValueError("المنتج لا ينتمي إلى متجر السلة")
        
        # التحقق من توفر المخزون
        if product.stock_quantity < quantity:
            raise ValueError(f"الكمية المطلوبة من {product.name} غير متوفرة في المخزون")
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=self,
            product=product,
            defaults={'quantity': quantity}
        )
        
        if not created:
            # إذا كان المنتج موجوداً بالفعل، نزيد الكمية
            new_quantity = cart_item.quantity + quantity
            if product.stock_quantity < new_quantity:
                raise ValueError(f"الكمية الإجمالية لـ {product.name} تتجاوز المخزون المتاح")
            cart_item.quantity = new_quantity
            cart_item.save()
        
        return cart_item
    
    def update_quantity(self, product, quantity):
        """تحديث كمية منتج في السلة"""
        if product.store != self.store:
            raise ValueError("المنتج لا ينتمي إلى متجر السلة")
        
        try:
            cart_item = CartItem.objects.get(cart=self, product=product)
            if quantity <= 0:
                cart_item.delete()
                return True
            else:
                if product.stock_quantity < quantity:
                    raise ValueError(f"الكمية المطلوبة من {product.name} غير متوفرة في المخزون")
                cart_item.quantity = quantity
                cart_item.save()
                return True
        except CartItem.DoesNotExist:
            return False
    
    def remove_product(self, product):
        """إزالة منتج من السلة"""
        if product.store != self.store:
            raise ValueError("المنتج لا ينتمي إلى متجر السلة")
        
        try:
            cart_item = CartItem.objects.get(cart=self, product=product)
            cart_item.delete()
            return True
        except CartItem.DoesNotExist:
            return False
    
    def clear_cart(self):
        """تفريغ السلة"""
        self.items.all().delete()
        self.coupon = None
        self.save()
    
    def get_item_count(self):
        return self.items.count()
    
    def has_product(self, product):
        return self.items.filter(product=product).exists()
    
    def get_item(self, product):
        try:
            return self.items.get(product=product)
        except CartItem.DoesNotExist:
            return None
    
    def is_empty(self):
        return self.items.count() == 0
    
    def validate_stock(self):
        errors = []
        for item in self.items.all():
            if item.product.stock_quantity < item.quantity:
                errors.append(f"الكمية المطلوبة من {item.product.name} غير متوفرة في المخزون")
        return errors

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('cart', 'product')
    
    def __str__(self):
        return f"{self.quantity} x {self.product.name}"
    
    def get_total_price(self):
        return self.product.price * self.quantity