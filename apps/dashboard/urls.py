from django.urls import path

from apps.dashboard import views

app_name = "dashboard"

urlpatterns = [
    path("login/", views.dashboard_login, name="login"),
    path("logout/", views.dashboard_logout, name="logout"),
    path("", views.dashboard_home, name="home"),
    path("profile/", views.dashboard_profile, name="profile"),
    path("settings/", views.dashboard_settings, name="settings"),
    path("messages/", views.messages_list, name="messages_list"),
    path("messages/<int:pk>/", views.message_detail, name="message_detail"),
    path("messages/<int:pk>/action/", views.message_action, name="message_action"),
    path("<slug:module_key>/", views.module_list, name="module_list"),
    path("<slug:module_key>/create/", views.module_create, name="module_create"),
    path("<slug:module_key>/<int:pk>/edit/", views.module_edit, name="module_edit"),
    path("<slug:module_key>/<int:pk>/delete/", views.module_delete, name="module_delete"),
    path("<slug:module_key>/<int:pk>/toggle/", views.module_toggle_publish, name="module_toggle"),
    path("<slug:module_key>/<int:pk>/reorder/", views.module_reorder, name="module_reorder"),
]
