from django.urls import path

from apps.documents import views

app_name = "documents"

urlpatterns = [
    path("<slug:slug>/view/", views.view_document, name="view"),
    path("<slug:slug>/download/", views.download_document, name="download"),
    path("<slug:slug>/preview/", views.document_preview_image, name="preview"),
]
