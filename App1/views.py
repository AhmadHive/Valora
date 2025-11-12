from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from .forms import PlatformSignUpForm,PlatformLoginForm,CreateStoreForm
from .models import payres, stores



def platform_home(request):

    data = payres.objects.all()
    return render(request, 'Home.html', {'data': data})

def general_signup(request):
    if request.method == 'POST':
        form = PlatformSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('create_store')  
    else:
        form = PlatformSignUpForm()
    return render(request, "SignUpForm.html", {"form": form})

def platform_login(request):
    """تسجيل الدخول على المنصة العامة."""
    if request.method == 'POST':
        form = PlatformLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, email=email, password=password)
            if user is not None and hasattr(user, 'user_type') and user.user_type == 'platform_user':
                login(request, user)
                messages.success(request, 'تم تسجيل الدخول بنجاح!')
                
                user_store = stores.objects.filter(owner=user).first()
                if user_store:
                    return redirect('store_page', slug=user_store.slug)
                else:
                    return redirect('create_store')
            else:
                messages.error(request, 'بيانات الدخول غير صحيحة أو ليس لديك صلاحية الدخول للمنصة')
    else:
        form = PlatformLoginForm()
    return render(request, 'login.html', {'form': form})

@login_required
def Create_Store(request):
    if not request.user.is_authenticated or not hasattr(request.user, 'user_type') or request.user.user_type != 'platform_user':
        messages.error(request, "يجب أن تكون مسجلاً كمالك منصة لإنشاء متجر.")
        return redirect('platform_login')

    if request.method == 'POST':
        form = CreateStoreForm(request.POST, request.FILES)
        if form.is_valid():
            store = form.save(commit=False)
            store.owner = request.user
            store.save()
            messages.success(request, 'تم إنشاء المتجر بنجاح!')
            return redirect('store_page', slug=store.slug)
        else:
            messages.error(request, 'النموذج غير صالح. يرجى التحقق من الحقول.')
    else:
        form = CreateStoreForm()
    return render(request, 'Create_Store.html', {'form': form})

def store_page(request, slug):
    """عرض صفحة المتجر."""
    store = get_object_or_404(stores, slug=slug)
    return render(request, "store_page.html", {"store": store})