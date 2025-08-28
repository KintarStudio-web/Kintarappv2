from django.contrib import admin
from .models import Project, Task, SubTask, TaskComment, ProjectComment, TaskFile, ProjectTeam

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "tenant", "status", "start_date", "end_date")
    search_fields = ("title", "description")
    list_filter = ("status", "tenant")

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "project", "priority", "status", "due_date")
    list_filter = ("status", "priority", "project")
    search_fields = ("title",)

admin.site.register(SubTask)
admin.site.register(TaskComment)
admin.site.register(ProjectComment)
admin.site.register(TaskFile)
admin.site.register(ProjectTeam)