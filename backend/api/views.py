from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Documentation, Repository
from .serializers import (
    DocumentationSerializer,
    GenerateDocsRequestSerializer,
    RepositorySerializer,
)
from .utils.clone_repo import clone_or_update_repo
from .utils.parse_repo import extract_symbols
from .utils.summarize import generate_readme
from .utils.semantic_search import search_similar_chunks
from .serializers import QueryRequestSerializer, ConversationSerializer
from .models import Conversation, Message


class HealthView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response({"status": "ok"})


class RepositoryListCreateView(generics.ListCreateAPIView):
    serializer_class = RepositorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Repository.objects.filter(owner=self.request.user).order_by("-id")

    def perform_create(self, serializer):
        instance = serializer.save(owner=self.request.user)
        instance.last_synced_at = timezone.now()
        instance.save(update_fields=["last_synced_at"])


class RepositoryRetrieveView(generics.RetrieveAPIView):
    queryset = Repository.objects.all()
    serializer_class = RepositorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Repository.objects.filter(owner=self.request.user)


class GenerateDocsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        payload = GenerateDocsRequestSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        repo_url = payload.validated_data.get("repo_url")
        local_path_input = payload.validated_data.get("local_path")

        if local_path_input:
            local_path = local_path_input
            commit_sha = "local"
            repo_name = str(local_path).rstrip("/").split("/")[-1]
            repository, _ = Repository.objects.get_or_create(
                owner=request.user,
                repo_url=repo_url or f"local://{local_path}",
                defaults={"repo_name": repo_name},
            )
        elif repo_url:
            repository, _ = Repository.objects.get_or_create(
                owner=request.user,
                repo_url=repo_url,
                defaults={
                    "repo_name": repo_url.rsplit("/", 1)[-1].replace(".git", ""),
                },
            )
            local_path, commit_sha = clone_or_update_repo(repo_url, request.user.id)
        else:
            return Response({"detail": "Provide either repo_url or local_path."}, status=status.HTTP_400_BAD_REQUEST)
        symbols = extract_symbols(local_path)
        readme_md, summary = generate_readme(symbols)

        last_doc = (
            Documentation.objects.filter(repository=repository).order_by("-version").first()
        )
        next_version = (last_doc.version + 1) if last_doc else 1

        doc = Documentation.objects.create(
            repository=repository,
            commit_sha=commit_sha,
            readme_markdown=readme_md,
            summary_json=summary,
            version=next_version,
        )

        return Response(DocumentationSerializer(doc).data, status=status.HTTP_201_CREATED)


class VersionsListView(generics.ListAPIView):
    serializer_class = DocumentationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        repo_id = self.kwargs["repo_id"]
        return Documentation.objects.filter(repository__id=repo_id, repository__owner=self.request.user).order_by("-version")


class VersionRetrieveView(generics.RetrieveAPIView):
    serializer_class = DocumentationSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Documentation.objects.all()

    def get_queryset(self):
        return Documentation.objects.filter(repository__owner=self.request.user)


class QueryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        payload = QueryRequestSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        repo_id = payload.validated_data["repository_id"]
        query = payload.validated_data["query"]
        conversation_id = payload.validated_data.get("conversation_id")

        # Ensure repository belongs to the user
        try:
            Repository.objects.get(id=repo_id, owner=request.user)
        except Repository.DoesNotExist:
            return Response({"detail": "Repository not found"}, status=status.HTTP_404_NOT_FOUND)

        # Retrieve relevant context
        results = search_similar_chunks(repo_id, query, top_k=5)
        context_snippets = []
        for chunk, score in results:
            header = f"FILE: {chunk.path} LINES: {chunk.start_line}-{chunk.end_line}\n"
            context_snippets.append(header + chunk.content)

        # Compose prompt for local LLM (fallback to summarize util for pattern)
        from .utils.summarize import _generate_basic_readme as basic_answer  # reuse simple generator

        symbols_like = {"modules": [{"path": "context", "functions": [], "classes": []}]}
        md, _ = basic_answer(symbols_like)
        answer = "\n\n".join([
            "Context:\n" + "\n\n".join(context_snippets[:3]),
            "Response:\n" + md,
        ])

        # Conversation memory
        if conversation_id:
            convo = Conversation.objects.filter(id=conversation_id, repository_id=repo_id).first()
        else:
            convo = Conversation.objects.create(repository_id=repo_id, title="Session")

        Message.objects.create(conversation=convo, role="user", content=query)
        Message.objects.create(conversation=convo, role="assistant", content=answer)

        return Response({"conversation": ConversationSerializer(convo).data, "answer": answer})


