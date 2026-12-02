from django.db import models
from django.contrib.auth.models import User
from apps.items.models import Item
from apps.claims.models import Claim


class Notification(models.Model):
    TYPE_CHOICES = (
        ('CLAIM_SUBMITTED', 'Claim Submitted'),
        ('CLAIM_APPROVED', 'Claim Approved'),
        ('CLAIM_REJECTED', 'Claim Rejected'),
        ('GENERAL', 'General'),
    )

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    actor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='acted_notifications'
    )
    notification_type = models.CharField(max_length=40, choices=TYPE_CHOICES, default='GENERAL')
    title = models.CharField(max_length=200, blank=True, default='')
    message = models.TextField()
    item = models.ForeignKey(Item, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification({self.notification_type}) -> {self.recipient.username}"
