from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import Document, Customer, Item, AuditLog
from .middleware import get_current_user
import json

def get_data(instance):
    data = {}
    for field in instance._meta.fields:
        val = getattr(instance, field.name)
        # Handle simple serialization
        if hasattr(val, 'isoformat'):
            val = val.isoformat()
        elif isinstance(val, (int, float, str, bool, type(None))):
            pass
        else:
            val = str(val)
        data[field.name] = val
    return data

@receiver(post_save, sender=Document)
@receiver(post_save, sender=Customer)
@receiver(post_save, sender=Item)
def log_save(sender, instance, created, **kwargs):
    user = get_current_user()
    if not user or not user.is_authenticated:
        return
        
    action = 'CREATE' if created else 'UPDATE'
    try:
        AuditLog.objects.create(
            user=user,
            action=action,
            model_name=sender.__name__,
            record_id=str(instance.pk),
            changes=get_data(instance)
        )
    except Exception as e:
        # Don't let logging fail the transaction
        pass

@receiver(post_delete, sender=Document)
@receiver(post_delete, sender=Customer)
@receiver(post_delete, sender=Item)
def log_delete(sender, instance, **kwargs):
    user = get_current_user()
    if not user or not user.is_authenticated:
        return
        
    try:
        AuditLog.objects.create(
            user=user,
            action='DELETE',
            model_name=sender.__name__,
            record_id=str(instance.pk),
            changes=get_data(instance)
        )
    except Exception as e:
        pass
