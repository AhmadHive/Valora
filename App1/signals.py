# App1/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Order, StoreAnalytics,Customer
from django.db.models import Sum



@receiver(post_save, sender=Order)
def update_store_analytics(sender, instance, created, **kwargs):
    if created and instance.is_paid:
        store = instance.store
        analytics, created = StoreAnalytics.objects.get_or_create(store=store)
        
        
        analytics.total_orders = Order.objects.filter(store=store, is_paid=True).count()
        analytics.total_sales = Order.objects.filter(store=store, is_paid=True).aggregate(
            Sum('total_price')
        )['total_price__sum'] or 0
        analytics.total_customers = Customer.objects.filter(store=store).count()
        analytics.save()