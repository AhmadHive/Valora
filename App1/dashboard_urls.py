from django.urls import path
from . import dashboard_views as views

app_name = "cp"

urlpatterns = [
    
    path("<slug:slug>/dashboard/", views.dashboard_home, name="home"),
    
    
    path("<slug:slug>/dashboard/settings/", views.store_settings, name="store_settings"),
    
    
    path("<slug:slug>/dashboard/products/", views.product_list, name="product_list"),
    path("<slug:slug>/dashboard/products/add/", views.product_add, name="product_add"),
    path("<slug:slug>/dashboard/products/<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("<slug:slug>/dashboard/products/<int:pk>/delete/", views.product_delete, name="product_delete"),
    path("<slug:slug>/dashboard/products/bulk-action/", views.product_bulk_action, name="product_bulk_action"),
    
    
    path("<slug:slug>/dashboard/categories/", views.category_list, name="category_list"),
    path("<slug:slug>/dashboard/categories/add/", views.category_add, name="category_add"),
    path("<slug:slug>/dashboard/categories/<int:pk>/edit/", views.category_edit, name="category_edit"),
    path("<slug:slug>/dashboard/categories/<int:pk>/delete/", views.category_delete, name="category_delete"),
    
    
    path("<slug:slug>/dashboard/brands/", views.brand_list, name="brand_list"),
    path("<slug:slug>/dashboard/brands/add/", views.brand_add, name="brand_add"),
    path("<slug:slug>/dashboard/brands/<int:pk>/edit/", views.brand_edit, name="brand_edit"),
    path("<slug:slug>/dashboard/brands/<int:pk>/delete/", views.brand_delete, name="brand_delete"),
    
    # Orders
    path("<slug:slug>/dashboard/orders/", views.order_list, name="order_list"),
    path("<slug:slug>/dashboard/orders/<int:pk>/", views.order_detail, name="order_detail"),
    path("<slug:slug>/dashboard/orders/<int:pk>/status/", views.order_update_status, name="order_update_status"),
    path("<slug:slug>/dashboard/orders/<int:pk>/add-note/", views.add_order_note, name="add_order_note"),
    
    # Customers
    path("<slug:slug>/dashboard/customers/", views.customer_list, name="customer_list"),
    path("<slug:slug>/dashboard/customers/<int:pk>/", views.customer_detail, name="customer_detail"),
    path("<slug:slug>/dashboard/customers/<int:pk>/export-orders/", views.customer_orders_export, name="customer_orders_export"),
    
    # Coupons
    path("<slug:slug>/dashboard/coupons/", views.coupon_list, name="coupon_list"),
    path("<slug:slug>/dashboard/coupons/add/", views.coupon_add, name="coupon_add"),
    path("<slug:slug>/dashboard/coupons/<int:pk>/edit/", views.coupon_edit, name="coupon_edit"),
    path("<slug:slug>/dashboard/coupons/<int:pk>/delete/", views.coupon_delete, name="coupon_delete"),
    
    # Reports & Analytics
    path("<slug:slug>/dashboard/api/sales-chart/", views.sales_chart_data, name="sales_chart_data"),
    
    # Additional Settings
    path("<slug:slug>/dashboard/seo/", views.store_seo, name="store_seo"),
    path('api/update-checkout/', views.update_checkout_api, name='update_checkout_api'),
    path('<slug:slug>/dashboard_stats/', views.dashboard_stats, name='dashboard_stats'),
    path('<slug:slug>/orders/<int:order_id>/update-payment/', views.update_order_payment_status, name='update_order_payment'),
    path('<slug:slug>/orders/<int:order_id>/mark-paid/', views.mark_order_as_paid, name='mark_order_paid'),
    
    # التقارير
    path('<slug:slug>/reports/sales/', views.sales_report, name='sales_report'),
    path('<slug:slug>/reports/analytics/', views.store_analytics, name='store_analytics'),
    path('<slug:slug>/dashboard/orders/bulk-payment/', views.bulk_update_payments, name='bulk_update_payments'),


]