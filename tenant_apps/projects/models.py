from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.db import models
from public_apps.tenants.models import Client, User
from tinymce.models import HTMLField
from django.utils.html import strip_tags
from django.utils.timezone import now
from common.storage import upload_to_tenant_and_app
import logging

logger = logging.getLogger(__name__)

class Project(models.Model):
    STATUS_CHOICES = [
        ('ongoing', 'W trakcie'),
        ('completed', 'Zakończone'),
        ('on_hold', 'Wstrzymano'),
        ('cancelled', 'Anulowano'),
        ('archived', 'Archiwum'),
    ]
    
    tenant = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=255)
    description = HTMLField(null=True, blank=True)
    attachments = models.FileField(upload_to=upload_to_tenant_and_app, null=True, blank=True)
    tags = models.CharField(max_length=255)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)
    budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ongoing')
    team_members = models.ManyToManyField(User, through='ProjectTeam', related_name='team_projects', blank=True)

    def delete(self, *args, **kwargs):
        self.team_members.clear()
        self.tasks.update(project=None)
        self.comments.all().delete()
        super().delete(*args, **kwargs)

    def __str__(self):
        return self.title


class Task(models.Model):
    TO_DO = 'TO_DO'
    IN_PROGRESS = 'IN_PROGRESS'
    DONE = 'DONE'
    ARCHIVED = 'ARCHIVED'
    STATUS_CHOICES = [
        (TO_DO, 'Do zrobienia'),
        (IN_PROGRESS, 'W trakcie'),
        (DONE, 'Zakończone'),
        (ARCHIVED, 'Archiwum'),
    ]
    STATUS_CLASSES = {
        TO_DO: 'bg-soft-danger text-danger',
        IN_PROGRESS: 'bg-soft-warning text-warning',
        DONE: 'bg-soft-success text-success',
        ARCHIVED: 'bg-soft-secondary text-secondary',
    }

    LOW = 'Low'
    MEDIUM = 'Medium'
    HIGH = 'High'
    PRIORITY_CHOICES = [
        (LOW, 'Niski'),
        (MEDIUM, 'Średni'),
        (HIGH, 'Wysoki'),
    ]
    PRIORITY_CLASSES = {
        LOW: 'bg-soft-secondary text-secondary',
        MEDIUM: 'bg-soft-warning text-warning',
        HIGH: 'bg-soft-danger text-danger',
    }

    title = models.CharField(max_length=100)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default=MEDIUM)
    description = HTMLField(null=True, blank=True)
    project = models.ForeignKey(Project, related_name='tasks', on_delete=models.SET_NULL, null=True)
    created_by = models.ForeignKey(User, related_name='created_tasks', on_delete=models.SET_NULL, null=True)
    assigned_to = models.ManyToManyField(User, related_name='assigned_tasks', blank=True)
    due_date = models.DateTimeField(null=True, blank=True)
    file = models.FileField(upload_to=upload_to_tenant_and_app, null=True, blank=True)
    additional_materials = HTMLField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=TO_DO)
    previous_status = models.CharField(max_length=20, choices=STATUS_CHOICES, null=True, blank=True)
    modified_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.project:
            raise ValueError("Zadanie musi być przypisane do projektu.")
        super().save(*args, **kwargs)

    def archive(self):
        self.previous_status = self.status
        self.status = self.ARCHIVED
        self.save()

    def get_status_class(self):
        return self.STATUS_CLASSES.get(self.status, 'bg-soft-secondary text-secondary')
    
    def get_priority_class(self):
        return self.PRIORITY_CLASSES.get(self.priority, 'bg-soft-secondary text-secondary')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Zadanie"
        verbose_name_plural = "Zadania"


class SubTask(models.Model):
    task = models.ForeignKey(Task, related_name='subtasks', on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    is_completed = models.BooleanField(default=False)


class TaskComment(models.Model):
    task = models.ForeignKey(Task, related_name='comments', on_delete=models.SET_NULL, null=True)
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    content = HTMLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Komentarz do zadania"
        verbose_name_plural = "Komentarze do zadań"

    def __str__(self):
        return f'{self.author} - {self.task}'


class ProjectComment(models.Model):
    project = models.ForeignKey(Project, related_name='comments', on_delete=models.SET_NULL, null=True)
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    content = HTMLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Komentarz do projektu'
        verbose_name_plural = 'Komentarze do projektów'

    def __str__(self):
        return f'{self.author} - {self.project}'


class TaskFile(models.Model):
    task = models.ForeignKey(Task, related_name='files', on_delete=models.SET_NULL, null=True)
    file = models.FileField(upload_to=upload_to_tenant_and_app)

    def __str__(self):
        return self.file.name


class ProjectTeam(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    role = models.CharField(
        max_length=50,
        choices=[
            ('member', 'Member'),
            ('admin', 'Admin'),
            ('owner', 'Owner'),
        ],
        default='member'
    )
    date_joined = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'project')

    def __str__(self):
        return f"{self.user.username} - {self.project.title} ({self.role})"


# Powiadomienia

@receiver(post_save, sender=ProjectComment)
def send_project_comment_notification(sender, instance, created, **kwargs):
    if created:
        project = instance.project
        subject = f"KintarApp | Nowy komentarz do projektu: {project.title}"
        message = render_to_string('emails/project_comment_notification.html', {
            'project': project,
            'comment': instance,
            'author': instance.author,
        })
        html_message = message
        recipients = [member.email for member in project.team_members.all() if member != instance.author]
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, recipients, html_message=html_message)


@receiver(post_save, sender=TaskComment)
def send_task_comment_notification(sender, instance, created, **kwargs):
    if created:
        task = instance.task
        subject = f"KintarApp | Nowy komentarz do zadania: {task.title}"
        html_message = render_to_string('emails/task_comment_notification.html', {
            'task': task,
            'comment': instance,
            'author': instance.author,
        })
        plain_message = strip_tags(html_message)
        recipients = [user.email for user in task.assigned_to.all() if user != instance.author]
        send_mail(subject, plain_message, settings.DEFAULT_FROM_EMAIL, recipients, html_message=html_message)


@receiver(post_save, sender=Task)
def send_task_status_change_notification(sender, instance, created, **kwargs):
    if not created and instance.status != instance.previous_status:
        assigned_users = instance.assigned_to.all()
        subject = f"KintarApp | Zadanie '{instance.title}' - Zmiana statusu"
        context = {
            'task': instance,
            'status': instance.get_status_display(),
            'project': instance.project,
            'due_date': instance.due_date,
            'assigned_users': assigned_users,
        }
        html_message = render_to_string('emails/task_status_notification.html', context)
        plain_message = strip_tags(html_message)
        for user in assigned_users:
            send_mail(subject, plain_message, settings.DEFAULT_FROM_EMAIL, [user.email], html_message=html_message)
