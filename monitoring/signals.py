from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import MeterReading


@receiver(post_save, sender=MeterReading)
def queue_reading_evaluation(sender, instance, created, **kwargs):
    if created:
        from .tasks import evaluate_meter_reading
        transaction.on_commit(lambda: evaluate_meter_reading.delay(instance.pk))
