from django.urls import path
from . import views

urlpatterns = [
    path('Home', views.platform_home, name='home'),
    path('platform_signup/', views.general_signup, name='general_signup'),
    path('platform_login/', views.platform_login, name='platform_login'),
    path('create-store/', views.Create_Store, name='create_store'),
    path('store/<slug:slug>/', views.store_page, name='store_page'),
]
