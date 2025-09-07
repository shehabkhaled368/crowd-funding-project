from django.urls import path
from . import views

app_name = "projects"

urlpatterns = [
    path("", views.project_list, name="list"),
    path("create/", views.project_create, name="create"),
    path("<int:pk>/", views.project_detail, name="detail"),
    path("<int:pk>/donate/", views.donate, name="donate"),
    path("<int:pk>/comment/", views.add_comment, name="add_comment"),
    path("<int:pk>/comment/<int:comment_id>/reply/", views.reply_comment, name="reply_comment"),
    path("<int:pk>/rate/", views.rate_project, name="rate_project"),
    path("<int:pk>/report/", views.report_project, name="report_project"),
    path("<int:pk>/comment/<int:comment_id>/report/", views.report_comment, name="report_comment"),
    path("<int:pk>/cancel/", views.cancel_project, name="cancel"),
    path("my-projects/", views.my_projects, name="my_projects"),
]
