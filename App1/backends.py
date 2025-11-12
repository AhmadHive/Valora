from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from .models import payres, Customer

UserModel = get_user_model()

class EmailBackend(ModelBackend):
    def authenticate(self, request, email=None, password=None, **kwargs):
        if email is None:
            return None
        
        # البحث في كلا النموذجين مع التحقق من نوع المستخدم
        try:
            # أولاً: البحث في نموذج payres (مستخدمي المنصة)
            user = payres.objects.get(email=email)
            if user.check_password(password) and user.user_type == 'platform_user':
                return user
        except payres.DoesNotExist:
            pass
            
        try:
            # ثانياً: البحث في نموذج Customer (عملاء المتاجر)
            user = Customer.objects.get(email=email)
            if user.check_password(password) and user.user_type == 'store_customer':
                return user
        except Customer.DoesNotExist:
            return None
            
        return None

    def get_user(self, user_id):
        try:
            # محاولة الحصول على المستخدم من كلا النموذجين
            try:
                return payres.objects.get(pk=user_id)
            except payres.DoesNotExist:
                return Customer.objects.get(pk=user_id)
        except (payres.DoesNotExist, Customer.DoesNotExist):
            return None