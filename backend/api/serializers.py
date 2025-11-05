from rest_framework import serializers

from .models import Documentation, Repository
from .models import Conversation, Message


class RepositorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Repository
        fields = [
            "id",
            "provider",
            "repo_url",
            "repo_name",
            "default_branch",
            "last_synced_at",
        ]
        read_only_fields = ["id", "last_synced_at"]


class DocumentationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Documentation
        fields = [
            "id",
            "repository",
            "commit_sha",
            "readme_markdown",
            "summary_json",
            "created_at",
            "version",
        ]
        read_only_fields = ["id", "created_at"]


class GenerateDocsRequestSerializer(serializers.Serializer):
    repo_url = serializers.URLField(required=False, allow_null=True, allow_blank=True)
    local_path = serializers.CharField(required=False, allow_null=True, allow_blank=True)


class QueryRequestSerializer(serializers.Serializer):
    repository_id = serializers.IntegerField()
    query = serializers.CharField()
    conversation_id = serializers.IntegerField(required=False)


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ["id", "role", "content", "created_at"]


class ConversationSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = ["id", "title", "created_at", "messages"]


