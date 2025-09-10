from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.contrib.auth.signals import user_logged_in, user_logged_out
from .models import Task, Category, UserActivityLog
import logging


logger = logging.getLogger(__name__)


def log_user_activity(user, action, description="", request=None):
    """Helper function to log user activity"""
    ip_address = None
    user_agent = ""
    
    if request:
        ip_address = getattr(request, 'META', {}).get('REMOTE_ADDR')
        user_agent = getattr(request, 'META', {}).get('HTTP_USER_AGENT', '')
    
    UserActivityLog.objects.create(
        user=user,
        action=action,
        description=description,
        ip_address=ip_address,
        user_agent=user_agent
    )


@receiver(post_save, sender=Task)
def log_task_save(sender, instance: Task, created, **kwargs):
    action = 'created' if created else 'updated'
    logger.info('Task %s: id=%s title=%s user=%s', action, instance.id, instance.title, instance.user_id)
    
    if created:
        log_user_activity(
            instance.user, 
            UserActivityLog.Action.TASK_CREATED,
            f"Created task: {instance.title}"
        )
    else:
        log_user_activity(
            instance.user, 
            UserActivityLog.Action.TASK_UPDATED,
            f"Updated task: {instance.title}"
        )


@receiver(post_delete, sender=Task)
def log_task_delete(sender, instance: Task, **kwargs):
    logger.info('Task deleted: id=%s title=%s user=%s', instance.id, instance.title, instance.user_id)
    log_user_activity(
        instance.user, 
        UserActivityLog.Action.TASK_DELETED,
        f"Deleted task: {instance.title}"
    )


@receiver(post_save, sender=Category)
def log_category_save(sender, instance: Category, created, **kwargs):
    action = 'created' if created else 'updated'
    logger.info('Category %s: id=%s name=%s user=%s', action, instance.id, instance.name, instance.user_id)
    
    if created:
        log_user_activity(
            instance.user, 
            UserActivityLog.Action.CATEGORY_CREATED,
            f"Created category: {instance.name}"
        )


@receiver(post_delete, sender=Category)
def log_category_delete(sender, instance: Category, **kwargs):
    logger.info('Category deleted: id=%s name=%s user=%s', instance.id, instance.name, instance.user_id)
    log_user_activity(
        instance.user, 
        UserActivityLog.Action.CATEGORY_DELETED,
        f"Deleted category: {instance.name}"
    )


@receiver(user_logged_in)
def user_login_log(sender, request, user, **kwargs):
    log_user_activity(
        user, 
        UserActivityLog.Action.USER_LOGIN,
        "User logged in",
        request
    )


@receiver(user_logged_out)
def user_logout_log(sender, request, user, **kwargs):
    log_user_activity(
        user, 
        UserActivityLog.Action.USER_LOGOUT,
        "User logged out",
        request
    )



