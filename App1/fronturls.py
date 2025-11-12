from django.urls import path
from . import customer_views as views  # استدعاء الملف الذي كتبناه

app_name = "storefront"

urlpatterns = [
    # الصفحة الرئيسية للمتجر
    path('<slug:store_slug>/', views.home_view, name='home'),

    # المنتجات
    path('<slug:store_slug>/products/', views.product_list_view, name='product_list'),
    path('<slug:store_slug>/products/<int:pk>/', views.product_detail_view, name='product_detail'),

    # تسجيل الدخول والخروج والاشتراك
    path('<slug:store_slug>/login/', views.store_login, name='store_login'),
    path('<slug:store_slug>/logout/', views.logout, name='store_logout'),
# إضافة المسار للتسجيل بعد الشراء
    # سلة التسوق
 path('<slug:store_slug>/cart/', views.cart_view, name='cart_view'),
    path('<slug:store_slug>/cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('<slug:store_slug>/cart/update/<int:item_id>/', views.update_cart, name='update_cart'),
    path('<slug:store_slug>/cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('<slug:store_slug>/cart/apply-coupon/', views.apply_coupon_view, name='apply_coupon'),
    

    # الدفع والطلبات
    path('<slug:store_slug>/checkout/', views.checkout_view, name='checkout'),
    # في urls.py
    path('order/<slug:store_slug>/<str:order_id>/', views.order_detail_view, name='order_detail'),
# في urls.py
    path('order-success/<slug:store_slug>/<int:order_id>/', views.order_success, name='order_success'),
    path('<slug:store_slug>/signup-after-checkout/', views.signup_after_checkout, name='signup_after_checkout'),
    path('<slug:store_slug>/signup/',views.signup_view,name='signup')
    ]
