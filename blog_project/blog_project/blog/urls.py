from django.urls import path
from . import views

app_name = "blog"

urlpatterns = [
    path("", views.article_list, name="article_list"),
    path("article/<int:pk>/", views.article_detail, name="article_detail"),
    path("article/create/", views.article_create, name="article_create"),
    path("article/<int:pk>/edit/", views.article_edit, name="article_edit"),
    path("article/<int:pk>/delete/", views.article_delete, name="article_delete"),
    path("article/<int:pk>/like/", views.like_article, name="like_article"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
]