from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Sum, Count, Q, F, Avg
from django.utils import timezone
from django.http import JsonResponse
from django.core.paginator import Paginator
import json
from django.views.decorators.http import require_POST

from datetime import timedelta

from .models import (
    stores, Product, Category, brands,
    Order, OrderItem, Customer, Coupon, StoreAnalytics
)
from .dashboard_forms import (
    StoreSettingsForm, ProductForm, CategoryForm, BrandForm,
    OrderStatusForm, CouponForm, CustomerNoteForm
)


def format_currency(value, currency_code):
    """دالة مساعدة لتنسيق العملة"""
    if value is None:
        value = 0
    
    currency_symbols = {
        'AED': 'د.إ', 'SAR': 'ر.س', 'KWD': 'د.ك', 'QAR': 'ر.ق',
        'BHD': 'د.ب', 'OMR': 'ر.ع', 'JOD': 'د.أ', 'SYP': 'ل.س',
        'LBP': 'ل.ل', 'IQD': 'د.ع', 'EGP': 'ج.م', 'DZD': 'د.ج',
        'MAD': 'د.م', 'TND': 'د.ت', 'SDG': 'ج.س', 'LYD': 'د.ل',
        'MRU': 'أ.م', 'EUR': '€', 'USD': '$'
    }
    
    symbol = currency_symbols.get(currency_code, currency_code)
    return f"{float(value):,.2f} {symbol}"


def add_currency_context(view_func):
    def wrapper(request, *args, **kwargs):
        response = view_func(request, *args, **kwargs)
        if isinstance(response, dict):
            store_slug = kwargs.get('slug')
            if store_slug:
                try:
                    store = stores.objects.get(slug=store_slug)
                    response['currency'] = store.Used_currency
                except stores.DoesNotExist:
                    response['currency'] = 'AED'
        return response
    return wrapper


def _get_owned_store_or_404(user, slug):
    """دالة مساعدة للحصول على متجر يملكه المستخدم"""
    return get_object_or_404(stores, slug=slug, owner=user)



def _get_owned_store_or_404(user, slug):
    return get_object_or_404(stores, slug=slug, owner=user)

@login_required
def dashboard_home(request, slug):
    store = _get_owned_store_or_404(request.user, slug)

    
    orders_qs = Order.objects.filter(store=store)
    products_qs = Product.objects.filter(store=store)
    customers_qs = Customer.objects.filter(store=store)

    
    revenue = orders_qs.filter(status='delivered', is_paid=True).aggregate(
        s=Sum('total_price')
    )['s'] or 0

    
    revenue_formatted = format_currency(revenue, store.Used_currency)

    
    orders_by_status = orders_qs.values('status').annotate(
        count=Count('id'),
        revenue=Sum('total_price', filter=Q(is_paid=True))
    )

    
    top_products = OrderItem.objects.filter(
        order__store=store
    ).values(
        'product__name', 'product__id'
    ).annotate(
        total_sold=Sum('quantity'),
        total_revenue=Sum(F('quantity') * F('price'))
    ).order_by('-total_sold')[:5]

    
    for product in top_products:
        product['total_revenue_formatted'] = format_currency(product['total_revenue'], store.Used_currency)

    
    recent_orders = orders_qs.select_related('customer').order_by('-created_at')[:5]

    
    new_customers = customers_qs.order_by('-created_at')[:5]

    stats = {
        "products": products_qs.count(),
        "orders": orders_qs.count(),
        "customers": customers_qs.count(),
        "revenue": revenue,
        "revenue_formatted": revenue_formatted,
        "orders_by_status": orders_by_status,
        "top_products": top_products,
        "recent_orders": recent_orders,
        "new_customers": new_customers,
    }
    
    return render(request, "cp/base_dashboard.html", {
        "store": store, 
        "stats": stats,
        "currency": store.Used_currency
    })

@login_required
def store_analytics(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    
    
    today = timezone.now().date()
    last_30_days = today - timedelta(days=30)
    
    
    orders_last_30 = Order.objects.filter(
        store=store,
        created_at__date__gte=last_30_days,
        is_paid=True
    ).values('created_at__date').annotate(
        count=Count('id'),
        revenue=Sum('total_price')
    ).order_by('created_at__date')
    
    
    products_by_category = Product.objects.filter(
        store=store
    ).values('category__name').annotate(
        count=Count('id')
    )
    
    
    customers_by_month = Customer.objects.filter(
        store=store,
        created_at__year=today.year
    ).values('created_at__month').annotate(
        count=Count('id')
    ).order_by('created_at__month')
    
    context = {
        "store": store,
        "orders_last_30": list(orders_last_30),
        "products_by_category": list(products_by_category),
        "customers_by_month": list(customers_by_month),
        "currency": store.Used_currency
    }
    
    return render(request, "cp/analytics.html", context)

@login_required
def store_settings(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    if request.method == "POST":
        form = StoreSettingsForm(request.POST, request.FILES, instance=store)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث إعدادات المتجر بنجاح.")
            return redirect("cp:store_settings", slug=slug)
        messages.error(request, "يرجى تصحيح الأخطاء أدناه.")
    else:
        form = StoreSettingsForm(instance=store)
    return render(request, "cp/store_settings.html", {"store": store, "form": form})



@login_required
def product_list(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    
    
    search_query = request.GET.get('search', '')
    category_filter = request.GET.get('category', '')
    status_filter = request.GET.get('status', '')
    
    products = Product.objects.filter(store=store)
    
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(sku__icontains=search_query)
        )
    
    if category_filter:
        products = products.filter(category_id=category_filter)
    
    if status_filter:
        products = products.filter(is_active=(status_filter == 'active'))
    
    
    sort_by = request.GET.get('sort', '-created_at')
    products = products.order_by(sort_by)
    
    
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    categories = Category.objects.filter(store=store)
    
    return render(request, "cp/product_list.html", {
        "store": store,
        "products": page_obj,
        "categories": categories,
        "search_query": search_query,
        "category_filter": category_filter,
        "status_filter": status_filter,
        "sort_by": sort_by
    })


@login_required
def product_add(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                obj = form.save(commit=False)
                obj.store = store
                obj.save()
                messages.success(request, "تم إنشاء المنتج بنجاح.")
                return redirect("cp:product_list", slug=slug)
            except Exception as e:
                messages.error(request, f"خطأ في حفظ المنتج: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = ProductForm()
    
    
    form.fields['category'].queryset = Category.objects.filter(store=store)
    form.fields['brand'].queryset = brands.objects.filter(store=store)
    
    return render(request, "cp/product_form.html", {
        "store": store,
        "form": form,
        "mode": "add",
        "currency": store.Used_currency
    })

@login_required
def product_edit(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    product = get_object_or_404(Product, pk=pk, store=store)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث المنتج بنجاح.")
            return redirect("cp:product_list", slug=slug)
        messages.error(request, "يرجى تصحيح الأخطاء أدناه.")
    else:
        form = ProductForm(instance=product)
        form.fields['category'].queryset = Category.objects.filter(store=store)
        form.fields['brand'].queryset = brands.objects.filter(store=store)
    
    return render(request, "cp/product_form.html", {"store": store, "form": form, "mode": "edit"})


@login_required
def product_delete(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    product = get_object_or_404(Product, pk=pk, store=store)
    product.delete()
    messages.success(request, "تم حذف المنتج بنجاح.")
    return redirect("cp:product_list", slug=slug)


@login_required
def product_bulk_action(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    if request.method == "POST":
        action = request.POST.get('action')
        product_ids = request.POST.getlist('product_ids')
        
        if action == 'activate':
            Product.objects.filter(id__in=product_ids, store=store).update(is_active=True)
            messages.success(request, "تم تفعيل المنتجات المحددة.")
        elif action == 'deactivate':
            Product.objects.filter(id__in=product_ids, store=store).update(is_active=False)
            messages.success(request, "تم إلغاء تفعيل المنتجات المحددة.")
        elif action == 'delete':
            Product.objects.filter(id__in=product_ids, store=store).delete()
            messages.success(request, "تم حذف المنتجات المحددة.")
    
    return redirect("cp:product_list", slug=slug)



@login_required
def category_list(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    cats = Category.objects.filter(store=store).order_by("sort_order", "name")
    return render(request, "cp/category_list.html", {"store": store, "categories": cats})




@login_required
def category_add(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    if request.method == "POST":
        form = CategoryForm(request.POST, request.FILES, store=store)  
        if form.is_valid():
            cat = form.save(commit=False)
            cat.store = store  
            cat.save()
            messages.success(request, "تم إنشاء الفئة بنجاح.")
            return redirect("cp:category_list", slug=slug)
        messages.error(request, "يرجى تصحيح الأخطاء أدناه.")
    else:
        form = CategoryForm(store=store)  
    return render(request, "cp/category_form.html", {"store": store, "form": form})

@login_required
def product_add(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, store=store)  
        if form.is_valid():
            try:
                obj = form.save(commit=False)
                obj.store = store
                obj.save()
                messages.success(request, "تم إنشاء المنتج بنجاح.")
                return redirect("cp:product_list", slug=slug)
            except Exception as e:
                messages.error(request, f"خطأ في حفظ المنتج: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = ProductForm(store=store)
    
    
    form.fields['category'].queryset = Category.objects.filter(store=store)
    form.fields['brand'].queryset = brands.objects.filter(store=store)
    
    return render(request, "cp/product_form.html", {
        "store": store,
        "form": form,
        "mode": "add",
        "currency": store.Used_currency
    })


@login_required
def category_edit(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    cat = get_object_or_404(Category, pk=pk, store=store)
    if request.method == "POST":
        form = CategoryForm(request.POST, request.FILES, instance=cat)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث الفئة بنجاح.")
            return redirect("cp:category_list", slug=slug)
        messages.error(request, "يرجى تصحيح الأخطاء أدناه.")
    else:
        form = CategoryForm(instance=cat)
        
        form.fields.pop('store', None)
    
    return render(request, "cp/category_form.html", {"store": store, "form": form})


@login_required
def category_delete(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    cat = get_object_or_404(Category, pk=pk, store=store)
    cat.delete()
    messages.success(request, "تم حذف الفئة بنجاح.")
    return redirect("cp:category_list", slug=slug)



@login_required
def brand_list(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    bs = brands.objects.filter(store=store)
    return render(request, "cp/brand_list.html", {"store": store, "brands": bs})


@login_required
def brand_add(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    
    if request.method == "POST":
        form = BrandForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                brand = form.save(commit=False)
                brand.store = store
                brand.save()
                messages.success(request, "تم إنشاء الماركة بنجاح.")
                return redirect("cp:brand_list", slug=slug)
            except Exception as e:
                messages.error(request, f"خطأ في حفظ الماركة: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = BrandForm()
    
    return render(request, "cp/brand_form.html", {
        "store": store,
        "form": form,
        "currency": store.Used_currency
    })

@login_required
def brand_edit(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    b = get_object_or_404(brands, pk=pk, store=store)
    if request.method == "POST":
        form = BrandForm(request.POST, request.FILES, instance=b)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث الماركة بنجاح.")
            return redirect("cp:brand_list", slug=slug)
        messages.error(request, "يرجى تصحيح الأخطاء أدناه.")
    else:
        form = BrandForm(instance=b)
        
        if 'store' in form.fields:
            form.fields.pop('store')
    
    return render(request, "cp/brand_form.html", {"store": store, "form": form})


@login_required
def brand_delete(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    b = get_object_or_404(brands, pk=pk, store=store)
    b.delete()
    messages.success(request, "تم حذف الماركة بنجاح.")
    return redirect("cp:brand_list", slug=slug)



@login_required
def order_list(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    
    
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    orders = Order.objects.filter(store=store).select_related("customer")
    
    if search_query:
        orders = orders.filter(
            Q(order_number__icontains=search_query) |
            Q(customer__name__icontains=search_query) |
            Q(customer__email__icontains=search_query) |
            Q(guest_email__icontains=search_query) |
            Q(guest_name__icontains=search_query)
        )
    
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    if date_from:
        orders = orders.filter(created_at__date__gte=date_from)
    
    if date_to:
        orders = orders.filter(created_at__date__lte=date_to)
    
    orders = orders.order_by('-created_at')
    
    paginator = Paginator(orders, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, "cp/order_list.html", {
        "store": store,
        "orders": page_obj,
        "search_query": search_query,
        "status_filter": status_filter,
        "date_from": date_from,
        "date_to": date_to
    })

@login_required
def order_update_status(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    order = get_object_or_404(Order, pk=pk, store=store)
    
    if request.method == "POST":
        form = OrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث حالة الطلب بنجاح.")
        else:
            messages.error(request, "بيانات غير صالحة.")
    
    return redirect("cp:order_detail", slug=slug, pk=pk)

@login_required
def order_detail(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    order = get_object_or_404(Order, pk=pk, store=store)
    items = order.items.select_related("product").all()
    status_form = OrderStatusForm(instance=order)
    
    
    customer_info = {}
    if order.customer:
        customer_info = {
            'name': order.customer.name,
            'email': order.customer.email,
            'phone': order.customer.phone,
            'type': 'مسجل'
        }
    else:
        customer_info = {
            'name': order.guest_name or 'زائر',
            'email': order.guest_email or 'لا يوجد',
            'phone': order.guest_phone or 'لا يوجد',
            'type': 'زائر'
        }
    
    return render(request, "cp/order_detail.html", {
        "store": store,
        "order": order,
        "items": items,
        "status_form": status_form,
        "customer_info": customer_info,
        "currency": store.Used_currency
    })


@login_required
def add_order_note(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    order = get_object_or_404(Order, pk=pk, store=store)
    
    if request.method == "POST":
        form = CustomerNoteForm(request.POST)
        if form.is_valid():
            
            note = form.cleaned_data['note']
            
            messages.success(request, "تم إضافة الملاحظة بنجاح.")
    
    return redirect("cp:order_detail", slug=slug, pk=pk)



@login_required
def customer_list(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    
    search_query = request.GET.get('search', '')
    customers = Customer.objects.filter(store=store)
    
    if search_query:
        customers = customers.filter(
            Q(name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )
    
    customers = customers.annotate(
        order_count=Count('orders'),
        total_spent=Sum('orders__total_price', filter=Q(orders__is_paid=True))
    ).order_by('-created_at')
    
    paginator = Paginator(customers, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, "cp/customer_list.html", {
        "store": store,
        "customers": page_obj,
        "search_query": search_query
    })


@login_required
def customer_detail(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    customer = get_object_or_404(Customer, pk=pk, store=store)
    
    orders = customer.orders.all().annotate(
        item_count=Count('items')
    ).order_by('-created_at')
    
    # إحصائيات العميل
    customer_stats = {
        'total_orders': orders.count(),
        'total_spent': orders.filter(is_paid=True).aggregate(
            Sum('total_price')
        )['total_price__sum'] or 0,
        'avg_order_value': orders.filter(is_paid=True).aggregate(
            Avg('total_price')
        )['total_price__avg'] or 0,
    }
    
    return render(request, "cp/customer_detail.html", {
        "store": store,
        "customer": customer,
        "orders": orders,
        "customer_stats": customer_stats
    })


@login_required
def customer_orders_export(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    customer = get_object_or_404(Customer, pk=pk, store=store)
    
    orders = customer.orders.all().values(
        'id', 'created_at', 'status', 'total_price', 'payment_method'
    )
    
    return JsonResponse(list(orders), safe=False)



@login_required
def coupon_list(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    coupons = Coupon.objects.filter(store=store).order_by("-valid_to")
    return render(request, "cp/coupon_list.html", {"store": store, "coupons": coupons})


@login_required
def coupon_add(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    if request.method == "POST":
        form = CouponForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.store = store  
            c.save()
            messages.success(request, "تم إنشاء الكوبون بنجاح.")
            return redirect("cp:coupon_list", slug=slug)
        messages.error(request, "يرجى تصحيح الأخطاء أدناه.")
    else:
        form = CouponForm()
        
        if 'store' in form.fields:
            form.fields.pop('store')
    
    return render(request, "cp/coupon_form.html", {"store": store, "form": form})


@login_required
def coupon_edit(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    c = get_object_or_404(Coupon, pk=pk, store=store)
    if request.method == "POST":
        form = CouponForm(request.POST, instance=c)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث الكوبون بنجاح.")
            return redirect("cp:coupon_list", slug=slug)
        messages.error(request, "يرجى تصحيح الأخطاء أدناه.")
    else:
        form = CouponForm(instance=c)
        
        if 'store' in form.fields:
            form.fields.pop('store')
    
    return render(request, "cp/coupon_form.html", {"store": store, "form": form})


@login_required
def coupon_delete(request, slug, pk):
    store = _get_owned_store_or_404(request.user, slug)
    c = get_object_or_404(Coupon, pk=pk, store=store)
    c.delete()
    messages.success(request, "تم حذف الكوبون بنجاح.")
    return redirect("cp:coupon_list", slug=slug)



@login_required
def sales_report(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    
    
    today = timezone.now().date()
    last_7_days = today - timedelta(days=7)
    last_30_days = today - timedelta(days=30)
    
    
    today_sales = Order.objects.filter(
        store=store, 
        created_at__date=today,
        is_paid=True
    ).aggregate(total=Sum('total_price'))['total'] or 0

    last_7_days_sales = Order.objects.filter(
        store=store,
        created_at__date__gte=last_7_days,
        is_paid=True
    ).aggregate(total=Sum('total_price'))['total'] or 0

    last_30_days_sales = Order.objects.filter(
        store=store,
        created_at__date__gte=last_30_days,
        is_paid=True
    ).aggregate(total=Sum('total_price'))['total'] or 0

    all_time_sales = Order.objects.filter(
        store=store,
        is_paid=True
    ).aggregate(total=Sum('total_price'))['total'] or 0
    
    # إصلاح استعلامات المنتجات الأكثر مبيعاً
    today_top_product = OrderItem.objects.filter(
        order__store=store, 
        order__created_at__date=today, 
        order__is_paid=True
    ).values('product__name').annotate(total=Sum('quantity')).order_by('-total').first()
    
    week_top_product = OrderItem.objects.filter(
        order__store=store, 
        order__created_at__date__gte=last_7_days, 
        order__is_paid=True
    ).values('product__name').annotate(total=Sum('quantity')).order_by('-total').first()
    
    month_top_product = OrderItem.objects.filter(
        order__store=store, 
        order__created_at__date__gte=last_30_days, 
        order__is_paid=True
    ).values('product__name').annotate(total=Sum('quantity')).order_by('-total').first()
    
    all_time_top_product = OrderItem.objects.filter(
        order__store=store, 
        order__is_paid=True
    ).values('product__name').annotate(total=Sum('quantity')).order_by('-total').first()
    
    # حساب متوسط قيمة الطلب مع معالجة القسمة على الصفر
    today_orders_count = Order.objects.filter(store=store, created_at__date=today, is_paid=True).count()
    week_orders_count = Order.objects.filter(store=store, created_at__date__gte=last_7_days, is_paid=True).count()
    month_orders_count = Order.objects.filter(store=store, created_at__date__gte=last_30_days, is_paid=True).count()
    all_time_orders_count = Order.objects.filter(store=store, is_paid=True).count()
    
    # تفاصيل المبيعات الحقيقية
    sales_details = {
        'today': {
            'orders': today_orders_count,
            'revenue': today_sales,
            'avg_order': today_sales / today_orders_count if today_orders_count > 0 else 0,
            'top_product': today_top_product
        },
        'week': {
            'orders': week_orders_count,
            'revenue': last_7_days_sales,
            'avg_order': last_7_days_sales / week_orders_count if week_orders_count > 0 else 0,
            'top_product': week_top_product
        },
        'month': {
            'orders': month_orders_count,
            'revenue': last_30_days_sales,
            'avg_order': last_30_days_sales / month_orders_count if month_orders_count > 0 else 0,
            'top_product': month_top_product
        },
        'all_time': {
            'orders': all_time_orders_count,
            'revenue': all_time_sales,
            'avg_order': all_time_sales / all_time_orders_count if all_time_orders_count > 0 else 0,
            'top_product': all_time_top_product
        }
    }

    # تنسيق جميع البيانات للعرض
    sales_data = {
        'today': float(today_sales),
        'last_7_days': float(last_7_days_sales),
        'last_30_days': float(last_30_days_sales),
        'all_time': float(all_time_sales),
    }
    
    # استخدام دالة تنسيق العملة
    sales_data_formatted = {
        'today': format_currency(today_sales, store.Used_currency),
        'last_7_days': format_currency(last_7_days_sales, store.Used_currency),
        'last_30_days': format_currency(last_30_days_sales, store.Used_currency),
        'all_time': format_currency(all_time_sales, store.Used_currency),
    }
    
    sales_details_formatted = {}
    for period, data in sales_details.items():
        sales_details_formatted[period] = {
            'orders': data['orders'],
            'revenue': format_currency(data['revenue'], store.Used_currency),
            'avg_order': format_currency(data['avg_order'], store.Used_currency),
            'top_product': data['top_product']
        }
    
    return render(request, "cp/sales_report.html", {
        "store": store,
        "sales_data": sales_data,
        "sales_data_formatted": sales_data_formatted,
        "sales_details": sales_details,
        "sales_details_formatted": sales_details_formatted,
        "currency": store.Used_currency
    })


# ---------------- API للرسوم البيانية ----------------
@login_required
def sales_chart_data(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    
    # بيانات للرسم البياني (آخر 7 أيام)
    today = timezone.now().date()
    dates = [today - timedelta(days=i) for i in range(6, -1, -1)]
    
    chart_data = []
    for date in dates:
        daily_sales = Order.objects.filter(
            store=store,
            created_at__date=date,
            is_paid=True
        ).aggregate(total=Sum('total_price'))['total'] or 0
        
        chart_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'sales': float(daily_sales)
        })
    
    return JsonResponse(chart_data, safe=False)

# ---------------- إعدادات إضافية ----------------
@login_required
def store_integrations(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    return render(request, "cp/integrations.html", {"store": store})


@login_required
def store_seo(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    
    if request.method == "POST":
        # معالجة بيانات SEO
        store.meta_title = request.POST.get('meta_title', '')[:60]
        store.meta_description = request.POST.get('meta_description', '')[:160]
        store.keywords = request.POST.get('keywords', '')
        
        try:
            store.save()
            messages.success(request, "تم تحديث إعدادات SEO بنجاح.")
        except Exception as e:
            messages.error(request, f"خطأ في الحفظ: {str(e)}")
        
        return redirect("cp:store_seo", slug=slug)
    
    # بيانات افتراضية إذا لم تكن موجودة
    seo_data = {
        'meta_title': store.meta_title or f"{store.Store_Name} - متجر إلكتروني",
        'meta_description': store.meta_description or f"{store.Store_Name} يقدم أفضل المنتجات بأسعار تنافسية",
        'keywords': store.keywords or "متجر, تسوق, منتجات, شراء"
    }
    
    return render(request, "cp/seo_settings.html", {
        "store": store,
        "seo_data": seo_data,
        "currency": store.Used_currency
    })

@require_POST
def update_checkout_api(request):
    # معالجة تحديث المبالغ عبر AJAX
    data = json.loads(request.body)
    
    # حساب المبالغ الجديدة
    subtotal = float(data.get('subtotal', 0))
    shipping_cost = float(data.get('shipping_cost', 0))
    discount = float(data.get('discount', 0))
    
    total = (subtotal - discount) + shipping_cost
    
    return JsonResponse({
        'success': True,
        'subtotal': subtotal,
        'shipping_cost': shipping_cost,
        'discount': discount,
        'total': total
    })

@login_required
def dashboard_stats(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    
    # الإحصائيات الأساسية
    stats = {
        'revenue': Order.objects.filter(store=store, is_paid=True).aggregate(total=Sum('total_price'))['total'] or 0,
        'orders': Order.objects.filter(store=store).count(),
        'products': Product.objects.filter(store=store).count(),
        'customers': Customer.objects.filter(store=store).count(),
    }
    
    # تنسيق العملة
    stats['revenue_formatted'] = format_currency(stats['revenue'], store.Used_currency)
    
    # الطلبات حسب الحالة
    orders_by_status = Order.objects.filter(store=store).values('status').annotate(count=Count('id'))
    stats['orders_by_status'] = [
        {'status': item['status'], 'count': item['count'], 'color': get_status_color(item['status'])}
        for item in orders_by_status
    ]
    
    # المنتجات الأكثر مبيعاً (الطلبات المدفوعة فقط)
    top_products = OrderItem.objects.filter(
        order__store=store, 
        order__is_paid=True
    ).values('product__name').annotate(
        total_sold=Sum('quantity'),
        total_revenue=Sum(F('quantity') * F('price'))
    ).order_by('-total_sold')[:5]
    
    for product in top_products:
        product['total_revenue_formatted'] = format_currency(product['total_revenue'], store.Used_currency)
    
    stats['top_products'] = top_products
    
    # العملاء الجدد
    stats['new_customers'] = Customer.objects.filter(store=store).order_by('-created_at')[:5]
    
    # بيانات المبيعات لآخر 30 يوم (الطلبات المدفوعة فقط)
    orders_last_30 = Order.objects.filter(
        store=store,
        created_at__date__gte=timezone.now().date() - timedelta(days=30),
        is_paid=True
    ).values('created_at__date').annotate(revenue=Sum('total_price')).order_by('created_at__date')
    
    return render(request, "cp/dashboard.html", {
        "store": store,
        "stats": stats,
        "orders_last_30": orders_last_30,
        "currency": store.Used_currency
    })

def get_status_color(status):
    """إرجاع لون حسب حالة الطلب"""
    colors = {
        'pending': '#f6c23e',
        'processing': '#36b9cc',
        'shipped': '#4e73df',
        'delivered': '#1cc88a',
        'cancelled': '#e74a3b',
    }
    return colors.get(status, '#858796')

def update_order_payment_status(request, slug, order_id):
    """تحديث حالة الدفع للطلب"""
    store = _get_owned_store_or_404(request.user, slug)
    order = get_object_or_404(Order, id=order_id, store=store)
    
    if request.method == "POST":
        is_paid = request.POST.get('is_paid') == 'true'
        order.is_paid = is_paid
        order.save()
        
        messages.success(request, f"تم تحديث حالة الدفع للطلب #{order.id}")
        return redirect('cp:order_detail', slug=slug, pk=order_id)
    
    return JsonResponse({'success': False, 'error': 'طلب غير صالح'})

def mark_order_as_paid(request, slug, order_id):
    """وظيفة مساعدة لوضع علامة مدفوع على الطلب"""
    store = _get_owned_store_or_404(request.user, slug)
    order = get_object_or_404(Order, id=order_id, store=store)
    
    order.is_paid = True
    order.save()
    
    messages.success(request, f"تم وضع علامة مدفوع على الطلب #{order.id}")
    return redirect('cp:order_detail', slug=slug, pk=order_id)


@login_required
def bulk_update_payments(request, slug):
    store = _get_owned_store_or_404(request.user, slug)
    
    if request.method == "POST":
        order_ids = request.POST.getlist('order_ids')
        is_paid = request.POST.get('is_paid') == 'true'
        
        Order.objects.filter(id__in=order_ids, store=store).update(is_paid=is_paid)
        
        messages.success(request, f"تم تحديث حالة الدفع لـ {len(order_ids)} طلب")
        return redirect('cp:order_list', slug=slug)
    
    return redirect('cp:order_list', slug=slug)