from django import forms
from django.utils.text import slugify
from .models import Product, Category, brands, Coupon, stores, Order

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description', 'image', 'is_active', 'sort_order']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'أدخل اسم الفئة'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'أدخل وصف الفئة'}),
            'sort_order': forms.NumberInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'name': 'اسم الفئة',
            'description': 'الوصف',
            'image': 'الصورة',
            'is_active': 'نشط',
            'sort_order': 'ترتيب العرض',
        }

    def __init__(self, *args, **kwargs):
        self.store = kwargs.pop('store', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        instance = super().save(commit=False)
        
        # تعيين المتجر إذا كان متوفراً
        if self.store:
            instance.store = self.store
        
        # إنشاء slug تلقائياً من الاسم فقط إذا كان المتجر متوفراً
        if instance.store and (not instance.slug or instance.slug == 'AA'):
            base_slug = slugify(instance.name, allow_unicode=True)
            slug = base_slug
            counter = 1
            
            # التحقق من عدم تكرار الـ slug ضمن نفس المتجر
            while Category.objects.filter(slug=slug, store=instance.store).exclude(pk=instance.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
                
            instance.slug = slug
        
        if commit:
            instance.save()
        
        return instance


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'short_description', 'category', 'brand', 
                 'price', 'discount_price', 'sku', 'stock_quantity', 'image', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'أدخل اسم المنتج'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'أدخل وصف المنتج'}),
            'short_description': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'أدخل وصف مختصر'}),
            'sku': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'أدخل SKU'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'discount_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'brand': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'name': 'اسم المنتج',
            'description': 'الوصف',
            'short_description': 'الوصف المختصر',
            'sku': 'SKU',
            'price': 'السعر',
            'discount_price': 'سعر الخصم',
            'stock_quantity': 'الكمية في المخزون',
            'image': 'الصورة',
            'category': 'الفئة',
            'brand': 'الماركة',
            'is_active': 'نشط',
        }

    def __init__(self, *args, **kwargs):
        self.store = kwargs.pop('store', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        instance = super().save(commit=False)
        
        # تعيين المتجر إذا كان متوفراً
        if self.store:
            instance.store = self.store
        
        # إنشاء slug تلقائياً من الاسم فقط إذا كان المتجر متوفراً
        if instance.store and not instance.slug:
            base_slug = slugify(instance.name, allow_unicode=True)
            slug = base_slug
            counter = 1
            
            # التحقق من عدم تكرار الـ slug ضمن نفس المتجر
            while Product.objects.filter(slug=slug, store=instance.store).exclude(pk=instance.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
                
            instance.slug = slug
        
        if commit:
            instance.save()
        
        return instance


class BrandForm(forms.ModelForm):
    class Meta:
        model = brands
        fields = ['name', 'img']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'أدخل اسم الماركة'}),
        }
        labels = {
            'name': 'اسم الماركة',
            'img': 'الشعار',
        }

    def __init__(self, *args, **kwargs):
        self.store = kwargs.pop('store', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        instance = super().save(commit=False)
        
        # تعيين المتجر إذا كان متوفراً
        if self.store:
            instance.store = self.store
        
        if commit:
            instance.save()
        
        return instance


class CouponForm(forms.ModelForm):
    class Meta:
        model = Coupon
        fields = ['code', 'discount_percent', 'is_active', 'valid_from', 'valid_to']
        widgets = {
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'أدخل كود الكوبون'}),
            'discount_percent': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
            'valid_from': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'valid_to': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }
        labels = {
            'code': 'كود الكوبون',
            'discount_percent': 'نسبة الخصم (%)',
            'is_active': 'نشط',
            'valid_from': 'صالح من',
            'valid_to': 'صالح إلى',
        }

    def __init__(self, *args, **kwargs):
        self.store = kwargs.pop('store', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        instance = super().save(commit=False)
        
        # تعيين المتجر إذا كان متوفراً
        if self.store:
            instance.store = self.store
        
        if commit:
            instance.save()
        
        return instance


# باقي النماذج تبقى كما هي بدون تغيير
class StoreSettingsForm(forms.ModelForm):
    class Meta:
        model = stores
        fields = ['Store_Name', 'logo', 'phone', 'Market_Email', 'Used_currency', 
                 'theme_color', 'text_color', 'button_color', 'header_color', 
                 'footer_color', 'background_color', 'font_family', 'logo_size',
                 'meta_title', 'meta_description', 'keywords']
        widgets = {
            'Store_Name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'Market_Email': forms.EmailInput(attrs={'class': 'form-control'}),
            'Used_currency': forms.Select(attrs={'class': 'form-control'}),
            'theme_color': forms.Select(attrs={'class': 'form-control'}),
            'text_color': forms.Select(attrs={'class': 'form-control'}),
            'button_color': forms.Select(attrs={'class': 'form-control'}),
            'header_color': forms.Select(attrs={'class': 'form-control'}),
            'footer_color': forms.Select(attrs={'class': 'form-control'}),
            'background_color': forms.Select(attrs={'class': 'form-control'}),
            'font_family': forms.Select(attrs={'class': 'form-control'}),
            'logo_size': forms.Select(attrs={'class': 'form-control'}),
            'meta_title': forms.TextInput(attrs={'class': 'form-control', 'maxlength': '60'}),
            'meta_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'maxlength': '160'}),
            'keywords': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'Store_Name': 'اسم المتجر',
            'logo': 'الشعار',
            'phone': 'الهاتف',
            'Market_Email': 'البريد الإلكتروني',
            'Used_currency': 'العملة',
            'theme_color': 'لون السمة',
            'text_color': 'لون النص',
            'button_color': 'لون الأزرار',
            'header_color': 'لون الهيدر',
            'footer_color': 'لون الفوتر',
            'background_color': 'لون الخلفية',
            'font_family': 'نوع الخط',
            'logo_size': 'حجم الشعار',
            'meta_title': 'عنوان SEO',
            'meta_description': 'وصف SEO',
            'keywords': 'الكلمات المفتاحية',
        }


class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'status': 'حالة الطلب',
        }


class CustomerNoteForm(forms.Form):
    note = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'أدخل ملاحظة هنا...'}),
        label='ملاحظة'
    )