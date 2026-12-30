from django.urls import path

from apps.portfolio import views

app_name = "portfolio"

urlpatterns = [
    path("", views.portfolio_index, name="index"),
    path("health/", views.health_check, name="health"),
    path("api/v1/portfolio/", views.portfolio_api_overview, name="api_overview"),
]
