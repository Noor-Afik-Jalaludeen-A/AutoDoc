from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Repository",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("provider", models.CharField(default="github", max_length=32)),
                ("repo_url", models.URLField()),
                ("repo_name", models.CharField(max_length=255)),
                ("default_branch", models.CharField(default="main", max_length=128)),
                ("last_synced_at", models.DateTimeField(blank=True, null=True)),
                (
                    "owner",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="repositories", to=settings.AUTH_USER_MODEL),
                ),
            ],
        ),
        migrations.AddIndex(
            model_name="repository",
            index=models.Index(fields=["owner", "repo_name"], name="api_reposit_owner_i_8f0768_idx"),
        ),
        migrations.CreateModel(
            name="Documentation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("commit_sha", models.CharField(blank=True, default="", max_length=64)),
                ("readme_markdown", models.TextField()),
                ("summary_json", models.JSONField(default=dict)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "repository",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="docs", to="api.repository"),
                ),
            ],
        ),
    ]





