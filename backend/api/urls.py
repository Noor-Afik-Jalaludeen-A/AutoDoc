from django.urls import path

from .views import (
    HealthView,
    GenerateDocsView,
    RepositoryListCreateView,
    RepositoryRetrieveView,
    VersionsListView,
    VersionRetrieveView,
    QueryView,
)

urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("repositories/", RepositoryListCreateView.as_view(), name="repo-list-create"),
    path("repositories/<int:pk>/", RepositoryRetrieveView.as_view(), name="repo-detail"),
    path("generate/", GenerateDocsView.as_view(), name="generate-docs"),
    path("repositories/<int:repo_id>/versions/", VersionsListView.as_view(), name="versions-list"),
    path("versions/<int:pk>/", VersionRetrieveView.as_view(), name="version-detail"),
    path("query/", QueryView.as_view(), name="query"),
]


