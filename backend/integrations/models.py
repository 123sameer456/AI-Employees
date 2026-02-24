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


class AIEmployee(models.Model):
    POSITION_CHOICES = [
        ('intern', 'Intern'),
        ('jr', 'Junior'),
        ('sr', 'Senior'),
        ('tl', 'Team Lead'),
        ('manager', 'Manager'),
        ('hod', 'Head of Department'),
    ]

    AI_MODEL_CHOICES = [
        ('openai-4o-mini', 'OpenAI GPT-4o Mini'),
        ('gemini-2.5-pro', 'Gemini 2.5 Pro'),
        ('claude-sonnet-4.6', 'Claude Sonnet 4.6'),
    ]

    EMPLOYMENT_STATUS_CHOICES = [
        ('hired', 'Hired'),
        ('fired', 'Fired'),
    ]

    name = models.CharField(max_length=255)
    job_title = models.CharField(max_length=255)
    job_description = models.TextField()
    position = models.CharField(max_length=20, choices=POSITION_CHOICES)
    ai_model = models.CharField(max_length=50, choices=AI_MODEL_CHOICES)
    employment_status = models.CharField(
        max_length=10, choices=EMPLOYMENT_STATUS_CHOICES, default='hired'
    )
    photo = models.ImageField(upload_to='employee_photos/', blank=True, null=True)
    # Many-to-many: which active integrations this employee can use
    integrations = models.ManyToManyField(
        Integration, blank=True, related_name='ai_employees'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'ai_employees'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} — {self.job_title}"
