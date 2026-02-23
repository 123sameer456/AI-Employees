from django.db import models


class Integration(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('deactive', 'Deactive'),
        ('enable', 'Enable'),
    ]

    logo = models.ImageField(upload_to='integration_logos/', blank=True, null=True)
    heading = models.CharField(max_length=255)
    paragraph = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='enable')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'integrations'
        ordering = ['-created_at']

    def __str__(self):
        return self.heading
