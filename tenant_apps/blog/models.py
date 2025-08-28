from django.db import models
from django.utils import timezone
from public_apps.tenants.models import User

class BlogCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class BlogTag(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class BlogPost(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Szkic'),
        ('pending', 'Oczekujący'),
        ('published', 'Opublikowany'),
        ('archived', 'Zarchiwizowany'),
    ]

    VISIBILITY_CHOICES = [
        ('public', 'Publiczny'),
        ('internal', 'Wewnętrzny'),
        ('private', 'Prywatny'),
    ]

    title = models.CharField("Tytuł", max_length=255)
    slug = models.SlugField(unique=True)
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    category = models.ForeignKey(BlogCategory, on_delete=models.SET_NULL, null=True, blank=True)
    tags = models.ManyToManyField(BlogTag, blank=True)
    content = models.TextField("Treść")
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    visibility = models.CharField(max_length=20, choices=VISIBILITY_CHOICES, default='public')

    publish_date = models.DateTimeField(default=timezone.now)
    expiration_date = models.DateTimeField(blank=True, null=True)
    seo_title = models.CharField(max_length=255, blank=True, null=True)
    seo_description = models.TextField(blank=True, null=True)
    
    cover_image = models.ImageField(upload_to='blog/covers/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    allow_comments = models.BooleanField(default=True)
    pinned = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class BlogAttachment(models.Model):
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='blog/attachments/')
    uploaded_at = models.DateTimeField(auto_now_add=True)


class BlogComment(models.Model):
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField(default=True)

    def __str__(self):
        return f'Komentarz {self.author} do {self.post}'


class BlogLike(models.Model):
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('post', 'user')