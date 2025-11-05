from django.contrib import admin

from .models import Documentation, Repository


@admin.register(Repository)
class RepositoryAdmin(admin.ModelAdmin):
    list_display = ("id", "owner", "repo_name", "provider", "last_synced_at")
    search_fields = ("repo_name", "repo_url", "owner__username")


@admin.register(Documentation)
class DocumentationAdmin(admin.ModelAdmin):
    list_display = ("id", "repository", "commit_sha", "created_at")
    search_fields = ("commit_sha",)





