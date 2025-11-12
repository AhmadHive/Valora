from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from functools import wraps
from django.http import Http404, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json
from decimal import Decimal
from .forms import StoreLoginForm, StoreSignupForm
from .models import stores, Customer, Category, Product, Cart, CartItem, Coupon, Order, OrderItem
from django.views.decorators.http import require_POST
from django.utils.crypto import get_random_string

# ------------------ Token Helpers ------------------
def get_cart_for_request(request, store):
    """
    دالة مساعدة للحصول على سلة التسوق المناسبة للطلب والمتجر
    """
    # إذا كان المستخدم مسجلاً وكعميل في هذا المتجر
    if request.user.is_authenticated and hasattr(request.user, 'user_type') and request.user.user_type == 'customer':
        try:
            customer = Customer.objects.get(email=request.user.email, store=store)
            cart, created = Cart.objects.get_or_create(store=store, customer=customer)
            return cart
        except Customer.DoesNotExist:
            pass
    
    # للزوار - استخدام token من الجلسة
    token = request.session.get('cart_token')
    if token:
        try:
            cart = Cart.objects.get(store=store, token=token, customer__isnull=True)
            return cart
        except Cart.DoesNotExist:
            pass
    
    # إنشاء سلة جديدة للزائر
    new_token = get_random_string(32)
    cart = Cart.objects.create(store=store, token=new_token)
    request.session['cart_token'] = new_token
    return cart

def get_client_token(request):
    """Get or create client token for cart session"""
    if not request.user.is_authenticated:
        if 'cart_token' not in request.session:
            import uuid
            request.session['cart_token'] = str(uuid.uuid4())
        return request.session['cart_token']
    else:
        return f"user_{request.user.id}"

def get_or_create_guest_cart(store, token):
    """Get or create cart for guest user using token"""
    try:
        cart = Cart.objects.get(store=store, token=token, customer=None)
        return cart
    except Cart.DoesNotExist:
        cart = Cart.objects.create(store=store, token=token, customer=None)
        return cart
    except Cart.MultipleObjectsReturned:
        carts = Cart.objects.filter(store=store, token=token, customer=None)
        cart = carts.first()
        for extra_cart in carts[1:]:
            extra_cart.delete()
        return cart

def transfer_guest_cart_to_customer(guest_cart, customer):
    """Transfer guest cart items to customer cart after login"""
    customer_cart, created = Cart.objects.get_or_create(
        store=guest_cart.store, 
        customer=customer
    )
    
    for guest_item in guest_cart.items.all():
        try:
            customer_item = CartItem.objects.get(cart=customer_cart, product=guest_item.product)
            customer_item.quantity += guest_item.quantity
            customer_item.save()
        except CartItem.DoesNotExist:
            guest_item.cart = customer_cart
            guest_item.save()
    
    guest_cart.delete()
    return customer_cart

# ------------------ Helpers ------------------
def _get_customer_or_404(user, store):
    """Verify customer belongs to store."""
    if not hasattr(user, 'user_type') or user.user_type != 'customer':
        raise Http404("You are not a customer for this store")
    
    try:
        return Customer.objects.get(user=user, store=store)
    except Customer.DoesNotExist:
        try:
            return Customer.objects.get(email=user.email, store=store)
        except Customer.DoesNotExist:
            raise Http404("Customer not found for this store")

# ------------------ Store & Customers ------------------
def store_logout(request, store_slug=None):
    logout(request)
    if store_slug:
        return redirect("storefront:store_login", store_slug=store_slug)
    return redirect("storefront:home", store_slug=store_slug)

def store_login(request, store_slug):
    store = get_object_or_404(stores, slug=store_slug)
    
    if request.method == 'POST':
        form = StoreLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password)
            
            if user is not None:
                try:
                    customer = Customer.objects.get(email=email, store=store)
                    if hasattr(user, 'user_type') and user.user_type == 'customer':
                        login(request, user)
                        
                        guest_token = get_client_token(request)
                        try:
                            guest_cart = Cart.objects.get(store=store, token=guest_token, customer=None)
                            transfer_guest_cart_to_customer(guest_cart, customer)
                        except Cart.DoesNotExist:
                            pass
                        
                        next_url = request.session.pop('next_url', None)
                        if next_url:
                            return redirect(next_url)
                        return redirect('storefront:home', store_slug=store.slug)
                    else:
                        messages.error(request, "You don't have customer access")
                except Customer.DoesNotExist:
                    messages.error(request, "This account is not connected to this store")
            else:
                messages.error(request, 'Invalid email or password')
    else:
        form = StoreLoginForm()
        
    return render(request, "storefront/store_login.html", {"form": form, "store": store})

def signup_view(request, store_slug):
    store = get_object_or_404(stores, slug=store_slug)
    
    checkout_redirect = request.session.get('checkout_redirect', False)
    pending_order = request.session.get('pending_order', None)
    
    if request.method == "POST":
        form = StoreSignupForm(request.POST)
        if form.is_valid():
            try:
                # 1. أنشئ مستخدم payres أولاً
                from django.contrib.auth import get_user_model
                User = get_user_model()
                
                email = form.cleaned_data['email']
                password = form.cleaned_data['password']
                name = form.cleaned_data['name']
                
                payres_user, created = User.objects.get_or_create(
                    email=email,
                    defaults={
                        'username': email,
                        'Name': name,
                        'user_type': 'customer'
                    }
                )
                
                if created:
                    payres_user.set_password(password)
                    payres_user.save()
                
                # 2. أنشئ سجل Customer
                customer = form.save(commit=False)
                customer.store = store
                customer.user_type = 'customer'
                customer.set_password(password)
                customer.save()
                
                # 3. نقل سلة الضيف
                guest_token = get_client_token(request)
                try:
                    guest_cart = Cart.objects.get(store=store, token=guest_token, customer=None)
                    transfer_guest_cart_to_customer(guest_cart, customer)
                except Cart.DoesNotExist:
                    pass
                
                # 4. تسجيل الدخول مباشرة بدون authenticate
                login(request, payres_user)
                
                # 5. أكمل عملية الطلب
                if checkout_redirect and pending_order:
                    order_data = {
                        'store': store,
                        'customer': customer,
                        'status': 'pending',
                        'payment_method': pending_order['payment_method'],
                        'shipping_method': pending_order['shipping_method'],
                        'shipping_cost': pending_order['shipping_cost'],
                        'total_price': pending_order['total_price'],
                        'is_paid': False
                    }
                    order = Order.objects.create(**order_data)
                    
                    cart = Cart.objects.get(store=store, customer=customer)
                    for item in cart.items.all():
                        OrderItem.objects.create(
                            order=order,
                            product=item.product,
                            quantity=item.quantity,
                            price=item.product.price
                        )
                    
                    cart.items.all().delete()
                    if hasattr(cart, 'coupon'):
                        cart.coupon = None
                        cart.save()
                    
                    request.session.pop('checkout_redirect', None)
                    request.session.pop('pending_order', None)
                    
                    messages.success(request, "Account created and order placed successfully!")
                    return redirect("storefront:order_success", store_slug=store_slug, order_id=order.id)
                
                messages.success(request, "Account created successfully!")
                return redirect("storefront:home", store_slug=store.slug)
                    
            except Exception as e:
                messages.error(request, f"Error: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = StoreSignupForm()
        
    return render(request, "storefront/signup.html", {
        "form": form, 
        "store": store,
        "checkout_redirect": checkout_redirect
    })
# ------------------ Products ------------------
def home_view(request, store_slug):
    store = get_object_or_404(stores, slug=store_slug)
    categories = Category.objects.filter(store=store, is_active=True)
    products = Product.objects.filter(store=store, is_active=True)
    return render(request, "storefront/product_list.html", {
        "store": store,
        "categories": categories,
        "products": products
    })

def product_list_view(request, store_slug):
    store = get_object_or_404(stores, slug=store_slug)
    categories = Category.objects.filter(store=store)
    products = Product.objects.filter(store=store)
    category_id = request.GET.get("category")
    if category_id:
        products = products.filter(category_id=category_id)
    return render(request, "storefront/product_list.html", {
        "store": store,
        "categories": categories,
        "products": products,
        "selected_category": category_id,
    })

def product_detail_view(request, store_slug, pk):
    store = get_object_or_404(stores, slug=store_slug)
    product = get_object_or_404(Product, id=pk, store=store)
    return render(request, "storefront/product_detail.html", {
        "store": store,
        "product": product
    })

def cart_view(request, store_slug):
    store = get_object_or_404(stores, slug=store_slug)
    cart = get_cart_for_request(request, store)
    
    # حساب المبالغ باستخدام الدوال الجديدة في نموذج Cart
    subtotal = cart.get_subtotal()
    discount = cart.get_discount()
    total = cart.get_total()
    
    return render(request, "storefront/cart.html", {
        "store": store,
        "cart": cart,
        "subtotal": subtotal,
        "discount": discount,
        "total": total
    })

@require_POST
def add_to_cart(request, store_slug, product_id):
    store = get_object_or_404(stores, slug=store_slug)
    product = get_object_or_404(Product, id=product_id, store=store)
    
    cart = get_cart_for_request(request, store)
    quantity = int(request.POST.get('quantity', 1))
    
    try:
        # استخدام الدالة الجديدة من النموذج
        cart.add_product(product, quantity)
        messages.success(request, f"تم إضافة {product.name} إلى السلة")
    except ValueError as e:
        messages.error(request, str(e))
    except Exception as e:
        messages.error(request, f"حدث خطأ أثناء إضافة المنتج: {str(e)}")
    
    return redirect("storefront:cart_view", store_slug=store_slug)

@require_POST
def update_cart(request, store_slug, item_id):
    store = get_object_or_404(stores, slug=store_slug)
    cart = get_cart_for_request(request, store)
    
    try:
        cart_item = CartItem.objects.get(id=item_id, cart=cart)
        new_quantity = int(request.POST.get('quantity', 1))
        
        # استخدام الدالة الجديدة من النموذج
        if cart.update_quantity(cart_item.product, new_quantity):
            messages.success(request, "تم تحديث الكمية")
        else:
            messages.error(request, "لم يتم العثور على المنتج في السلة")
                
    except CartItem.DoesNotExist:
        messages.error(request, "لم يتم العثور على المنتج في السلة")
    
    return redirect("storefront:cart_view", store_slug=store_slug)

@require_POST
def remove_from_cart(request, store_slug, item_id):
    store = get_object_or_404(stores, slug=store_slug)
    cart = get_cart_for_request(request, store)
    
    try:
        cart_item = CartItem.objects.get(id=item_id, cart=cart)
        product_name = cart_item.product.name
        
        # استخدام الدالة الجديدة من النموذج
        if cart.remove_product(cart_item.product):
            messages.success(request, f"تم إزالة {product_name} من السلة")
        else:
            messages.error(request, "لم يتم العثور على المنتج في السلة")
            
    except CartItem.DoesNotExist:
        messages.error(request, "لم يتم العثور على المنتج في السلة")
    
    return redirect("storefront:cart_view", store_slug=store_slug)
@require_POST
def apply_coupon_view(request, store_slug):
    if request.method == "POST":
        code = request.POST.get("coupon_code", "").strip()
        store = get_object_or_404(stores, slug=store_slug)
        
        token = get_client_token(request)
        
        if request.user.is_authenticated and hasattr(request.user, 'user_type') and request.user.user_type == 'customer':
            try:
                customer = _get_customer_or_404(request.user, store)
                cart = get_object_or_404(Cart, store=store, customer=customer)
            except Http404:
                cart = get_or_create_guest_cart(store, token)
        else:
            cart = get_or_create_guest_cart(store, token)

        try:
            coupon = Coupon.objects.get(
                store=store,
                code=code,
                is_active=True,
                valid_from__lte=timezone.now(),
                valid_to__gte=timezone.now()
            )
            cart.coupon = coupon
            cart.save()
            messages.success(request, f"Coupon {coupon.code} applied!")
        except Coupon.DoesNotExist:
            messages.error(request, "Invalid coupon")

    return redirect("storefront:cart_view", store_slug=store_slug)

# ------------------ Orders ------------------
def checkout_view(request, store_slug):
    store = get_object_or_404(stores, slug=store_slug)
    
    # الحصول على السلة
    cart = get_cart_for_request(request, store)
    
    # تحديد إذا كان زائراً أو عميلاً
    is_guest = True
    customer = None
    
    if request.user.is_authenticated and hasattr(request.user, 'user_type') and request.user.user_type == 'customer':
        try:
            customer = Customer.objects.get(email=request.user.email, store=store)
            is_guest = False
        except Customer.DoesNotExist:
            is_guest = True

    if cart.items.count() == 0:
        messages.error(request, "سلة التسوق فارغة")
        return redirect("storefront:cart_view", store_slug=store.slug)

    # حساب المبالغ
    subtotal = cart.get_subtotal()
    discount = cart.get_discount()
    shipping_cost = Decimal('0.00')
    total = (subtotal - discount) + shipping_cost

    # متغير للتحكم في إظهار نموذج الزائر
    show_guest_form = False
    guest_email = ''
    guest_name = ''
    guest_phone = ''

    if request.method == "POST":
        action = request.POST.get('action', 'guest_checkout')
        payment_method = request.POST.get("payment_method", "cash")
        shipping_method = request.POST.get("shipping_method", "standard")
        shipping_address = request.POST.get("shipping_address", "")
        shipping_city = request.POST.get("shipping_city", "")
        shipping_country = request.POST.get("shipping_country", "")
        
        # بيانات الطلب الأساسية (بدون كائن store)
        order_data = {
            'status': 'pending',
            'payment_method': payment_method,
            'shipping_method': shipping_method,
            'shipping_address': shipping_address,
            'shipping_city': shipping_city,
            'shipping_country': shipping_country,
            'shipping_cost': float(shipping_cost),
            'total_price': float(total),
            'store_slug': store.slug  # حفظ slug بدلاً من كائن store
        }
        
        if action == 'guest_checkout':
            # معالجة الشراء كزائر
            guest_email = request.POST.get('guest_email', '')
            guest_name = request.POST.get('guest_name', '')
            guest_phone = request.POST.get('guest_phone', '')
            
            if not guest_email:
                messages.error(request, "يرجى إدخال البريد الإلكتروني")
                show_guest_form = True
            else:
                # إنشاء الطلب مباشرة
                order = Order.objects.create(
                    store=store,
                    status='pending',
                    payment_method=payment_method,
                    shipping_method=shipping_method,
                    shipping_address=shipping_address,
                    shipping_city=shipping_city,
                    shipping_country=shipping_country,
                    shipping_cost=shipping_cost,
                    total_price=total,
                    guest_email=guest_email,
                    guest_name=guest_name,
                    guest_phone=guest_phone,
                    is_paid=False
                )
                
                # إضافة العناصر إلى الطلب
                for item in cart.items.all():
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        quantity=item.quantity,
                        price=item.product.price
                    )
                
                # تفريغ السلة
                cart.items.all().delete()
                
                messages.success(request, f"تم تقديم الطلب بنجاح! رقم الطلب: {order.order_number}")
                return redirect("storefront:order_success", store_slug=store.slug, order_id=order.id)
        
        elif action == 'create_account':
            # حفظ البيانات للتسجيل لاحقاً
            guest_email = request.POST.get('guest_email', '')
            guest_name = request.POST.get('guest_name', '')
            guest_phone = request.POST.get('guest_phone', '')
            
            if not guest_email:
                messages.error(request, "يرجى إدخال البريد الإلكتروني")
                show_guest_form = True
            else:
                # حفظ بيانات الطلب في الجلسة (بدون كائنات Django)
                request.session['pending_order'] = {
                    **order_data,
                    'guest_email': guest_email,
                    'guest_name': guest_name,
                    'guest_phone': guest_phone
                }
                request.session['checkout_redirect'] = True
                
                # استخدام signup_after_checkout بدلاً من signup
                return redirect("storefront:signup_after_checkout", store_slug=store.slug)
        
        else:
            messages.error(request, "يرجى اختيار طريقة الدفع")
    
    else:
        # إذا كان طلب GET، نعرض نموذج الزائر للزوار
        show_guest_form = is_guest

    return render(request, "storefront/checkout.html", {
        "store": store,
        "cart": cart,
        "subtotal": subtotal,
        "discount": discount,
        "shipping_cost": shipping_cost,
        "total": total,
        "is_guest": is_guest,
        "show_guest_form": show_guest_form,
        "guest_email": guest_email,
        "guest_name": guest_name,
        "guest_phone": guest_phone,
        "customer": customer
    })
@login_required
def order_success(request, store_slug, order_id):
    store = get_object_or_404(stores, slug=store_slug)
    order = get_object_or_404(Order, store=store, id=order_id)
    
    return render(request, "storefront/order_success.html", {
        "store": store,
        "order": order
    })
# ------------------ API Endpoints ------------------
@csrf_exempt
@require_POST
def api_add_to_cart(request, store_slug):
    try:
        data = json.loads(request.body)
        product_id = data.get('product_id')
        quantity = int(data.get('quantity', 1))
        
        store = get_object_or_404(stores, slug=store_slug)
        product = get_object_or_404(Product, id=product_id, store=store)
        
        token = get_client_token(request)
        
        if request.user.is_authenticated and hasattr(request.user, 'user_type') and request.user.user_type == 'customer':
            try:
                customer = _get_customer_or_404(request.user, store)
                cart, _ = Cart.objects.get_or_create(store=store, customer=customer)
            except Http404:
                cart = get_or_create_guest_cart(store, token)
        else:
            cart = get_or_create_guest_cart(store, token)

        cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            cart_item.quantity += quantity
        else:
            cart_item.quantity = quantity
            
        cart_item.save()
        
        return JsonResponse({
            'success': True,
            'message': f"Added {product.name} to cart",
            'cart_count': cart.items.count()
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)
    
def order_detail_view(request, store_slug, order_number):
    store = get_object_or_404(stores, slug=store_slug)
    
    # البحث عن الطلب باستخدام order_number والمتجر لمنع التداخل
    order = get_object_or_404(Order, store=store, order_number=order_number)
    
    # التحقق من صلاحية المستخدم لعرض الطلب
    can_view = False
    
    if request.user.is_authenticated:
        # إذا كان مالك المتجر
        if request.user == store.owner:
            can_view = True
        # إذا كان العميل صاحب الطلب
        elif hasattr(request.user, 'user_type') and request.user.user_type == 'customer':
            try:
                customer = _get_customer_or_404(request.user, store)
                if order.customer == customer:
                    can_view = True
            except Http404:
                pass
        # إذا كان طلب زائر والزائر هو نفسه
        elif order.guest_email and order.guest_email == request.user.email:
            can_view = True
    
    if not can_view:
        raise Http404("لا تملك صلاحية عرض هذا الطلب")
    
    return render(request, "storefront/order_detail.html", {
        "store": store,
        "order": order,
        "items": order.items.all()
    })

def signup_after_checkout(request, store_slug):
    """معالجة التسجيل بعد عملية شراء"""
    if 'pending_order' not in request.session:
        return redirect("storefront:home", store_slug=store_slug)
    
    store = get_object_or_404(stores, slug=store_slug)
    
    if request.method == "POST":
        # معالجة تسجيل المستخدم
        email = request.POST.get('email')
        password = request.POST.get('password')
        name = request.POST.get('name')
        
        try:
            # التحقق إذا كان البريد الإلكتروني موجوداً مسبقاً
            if Customer.objects.filter(email=email, store=store).exists():
                messages.error(request, "هذا البريد الإلكتروني مسجل مسبقاً")
                return render(request, "storefront/signup.html", {
                    "store": store,
                    "email": request.session.get('pending_order', {}).get('guest_email', '')
                })
            
            # إنشاء العميل
            customer = Customer.objects.create_user(
                email=email,
                password=password,
                name=name,
                store=store
            )
            
            # استعادة بيانات الطلب من الجلسة
            order_data = request.session['pending_order']
            
            # إنشاء الطلب
            order = Order.objects.create(
                store=store,
                customer=customer,
                status='pending',
                payment_method=order_data['payment_method'],
                shipping_method=order_data['shipping_method'],
                shipping_address=order_data.get('shipping_address', ''),
                shipping_city=order_data.get('shipping_city', ''),
                shipping_country=order_data.get('shipping_country', ''),
                shipping_cost=Decimal(str(order_data['shipping_cost'])),
                total_price=Decimal(str(order_data['total_price'])),
                is_paid=False
            )
            
            # نقل عناصر السلة إلى الطلب
            cart = get_cart_for_request(request, store)
            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )
            
            # تنظيف السلة
            cart.items.all().delete()
            
            # تنظيف الجلسة
            request.session.pop('pending_order', None)
            request.session.pop('checkout_redirect', None)
            
            # تسجيل الدخول تلقائياً
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
            
            messages.success(request, f"تم إنشاء الحساب والطلب بنجاح! رقم الطلب: #{order.id}")
            return redirect("storefront:order_success", store_slug=store.slug, order_id=order.id)
            
        except Exception as e:
            messages.error(request, f"خطأ في إنشاء الحساب: {str(e)}")
    
    # عرض نموذج التسجيل
    return render(request, "storefront/signup.html", {
        "store": store,
        "email": request.session.get('pending_order', {}).get('guest_email', ''),
        "checkout_redirect": True
    })
