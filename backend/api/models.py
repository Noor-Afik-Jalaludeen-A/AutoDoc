from django.conf import settings
from django.db import models


class Repository(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="repositories")
    provider = models.CharField(max_length=32, default="github")
    repo_url = models.URLField()
    repo_name = models.CharField(max_length=255)
    default_branch = models.CharField(max_length=128, default="main")
    last_synced_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["owner", "repo_name"]),
        ]

    def __str__(self) -> str:
        return f"{self.owner_id}:{self.repo_name}"


class Documentation(models.Model):
    repository = models.ForeignKey(Repository, on_delete=models.CASCADE, related_name="docs")
    commit_sha = models.CharField(max_length=64, blank=True, default="")
    readme_markdown = models.TextField()
    summary_json = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    version = models.PositiveIntegerField(default=1)

    def __str__(self) -> str:
        return f"docs:{self.repository_id}:{self.commit_sha[:7]}"


class CodeChunk(models.Model):
    repository = models.ForeignKey(Repository, on_delete=models.CASCADE, related_name="chunks")
    path = models.CharField(max_length=512)
    start_line = models.IntegerField(default=0)
    end_line = models.IntegerField(default=0)
    language = models.CharField(max_length=32, default="text")
    content = models.TextField()

    def __str__(self) -> str:
        return f"chunk:{self.repository_id}:{self.path}:{self.start_line}-{self.end_line}"


class ChunkEmbedding(models.Model):
    chunk = models.OneToOneField(CodeChunk, on_delete=models.CASCADE, related_name="embedding")
    model = models.CharField(max_length=128, default="sentence-transformers/all-MiniLM-L6-v2")
    vector = models.JSONField(default=list)


class Conversation(models.Model):
    repository = models.ForeignKey(Repository, on_delete=models.CASCADE, related_name="conversations")
    title = models.CharField(max_length=255, default="Session")
    created_at = models.DateTimeField(auto_now_add=True)


class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=16, choices=(("user", "user"), ("assistant", "assistant")))
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


