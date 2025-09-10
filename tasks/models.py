from django.db import models
from django.conf import settings
from django.utils import timezone


class Category(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=120)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('user', 'name')
        ordering = ('name',)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.name}"


class Task(models.Model):
    class Priority(models.IntegerChoices):
        LOW = 1, 'low'
        MEDIUM = 2, 'medium'
        HIGH = 3, 'high'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_completed = models.BooleanField(default=False)
    priority = models.IntegerField(choices=Priority.choices, default=Priority.MEDIUM)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self) -> str:  # pragma: no cover
        return self.title


class UserActivityLog(models.Model):
    class Action(models.TextChoices):
        TASK_CREATED = 'task_created', 'Task Created'
        TASK_UPDATED = 'task_updated', 'Task Updated'
        TASK_DELETED = 'task_deleted', 'Task Deleted'
        TASK_TOGGLED = 'task_toggled', 'Task Toggled'
        CATEGORY_CREATED = 'category_created', 'Category Created'
        CATEGORY_DELETED = 'category_deleted', 'Category Deleted'
        USER_REGISTERED = 'user_registered', 'User Registered'
        USER_LOGIN = 'user_login', 'User Login'
        USER_LOGOUT = 'user_logout', 'User Logout'
        PASSWORD_RESET = 'password_reset', 'Password Reset'
        EXPORT_CSV = 'export_csv', 'CSV Export'
        EXPORT_PDF = 'export_pdf', 'PDF Export'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='activity_logs')
    action = models.CharField(max_length=20, choices=Action.choices)
    description = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.user.email} - {self.get_action_display()} at {self.created_at}"

# Create your models here.