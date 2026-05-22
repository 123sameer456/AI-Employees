from django.db import models
from django.contrib.auth.models import User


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
    profile = models.ForeignKey(
        'UserProfile', on_delete=models.CASCADE, related_name='ai_employees', null=True, blank=True
    )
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


class AITeam(models.Model):
    TEAM_STATUS_CHOICES = [
        ('hired', 'Hired'),
        ('fired', 'Fired'),
    ]

    name = models.CharField(max_length=255)
    goal = models.TextField(help_text='Goal / purpose / focus of the team')
    profile = models.ForeignKey(
        'UserProfile', on_delete=models.CASCADE, related_name='ai_teams', null=True, blank=True
    )
    team_lead = models.ForeignKey(
        AIEmployee,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='led_teams',
    )
    members = models.ManyToManyField(
        AIEmployee,
        blank=True,
        related_name='teams',
    )
    status = models.CharField(
        max_length=10, choices=TEAM_STATUS_CHOICES, default='hired'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'ai_teams'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class TeamResource(models.Model):
    RESOURCE_TYPE_CHOICES = [
        ('file', 'File'),
        ('url', 'URL'),
    ]

    team = models.ForeignKey(AITeam, on_delete=models.CASCADE, related_name='resources')
    resource_type = models.CharField(max_length=10, choices=RESOURCE_TYPE_CHOICES)
    file = models.FileField(upload_to='team_resources/', blank=True, null=True)
    url = models.URLField(blank=True, null=True)
    name = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'team_resources'

    def __str__(self):
        return f"{self.team.name} — {self.name or self.url or 'file'}"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    agency_logo = models.ImageField(upload_to='agency_logos/', blank=True, null=True)
    platform_keys = models.JSONField(default=dict, blank=True)  # legacy — superseded by AccountIntegration

    class Meta:
        db_table = 'user_profiles'

    def __str__(self):
        return f"{self.user.username}'s Profile"


class AccountIntegration(models.Model):
    """
    Stores per-account (UserProfile) API keys for each subscribed Integration.

    Replaces the flat platform_keys JSONField — each integration gets its own
    row so keys are properly relational, auditable, and extensible.

    key_env_name: the environment-variable name the MCP server reads, e.g.
                  "TAVILY_API_KEY", "FACEBOOK_ACCESS_TOKEN", etc.
    """
    profile     = models.ForeignKey(
        UserProfile, on_delete=models.CASCADE, related_name='account_integrations'
    )
    integration = models.ForeignKey(
        Integration, on_delete=models.CASCADE, related_name='account_integrations'
    )
    api_key      = models.TextField()
    key_env_name = models.CharField(max_length=100)   # e.g. "TAVILY_API_KEY"
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        db_table        = 'account_integrations'
        unique_together = [['profile', 'integration']]

    def __str__(self):
        return f"{self.profile.user.username} → {self.integration.heading}"


class UserIntegration(models.Model):
    """
    Tracks the subscription status (active/deactive/enable) of an Integration 
    for a specific UserProfile.
    """
    profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='user_integrations')
    integration = models.ForeignKey(Integration, on_delete=models.CASCADE, related_name='user_integrations')
    status = models.CharField(max_length=20, choices=Integration.STATUS_CHOICES, default='enable')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_integrations'
        unique_together = [['profile', 'integration']]

    def __str__(self):
        return f"{self.profile.user.username} - {self.integration.heading} ({self.status})"


class UserMedia(models.Model):
    """
    Stores images and videos uploaded by users privately to their account.
    """
    MEDIA_TYPE_CHOICES = [
        ('image', 'Image'),
        ('video', 'Video'),
    ]
    
    profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='media_vault')
    file = models.FileField(upload_to='user_media/')
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_media'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.profile.user.username} - {self.file.name}"
