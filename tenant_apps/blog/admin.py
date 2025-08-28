from django.contrib import admin
from .models import BlogCategory, BlogTag, BlogPost, BlogAttachment, BlogComment, BlogLike

admin.site.register(BlogCategory)
admin.site.register(BlogTag)

@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "status", "visibility", "publish_date")
    list_filter = ("status", "visibility", "category")
    search_fields = ("title", "content")

admin.site.register(BlogAttachment)
admin.site.register(BlogComment)
admin.site.register(BlogLike)