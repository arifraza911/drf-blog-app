from django.contrib import admin
from django.urls import path, include
from Blog.views import *

urlpatterns = [
      path("blog/", BlogView.as_view(), name="blogs"),
      path("create_blog/", CreateBlogView.as_view(), name="create_blog"),
      path("create_comment/", CreateCommentView.as_view(), name="create_comment"),
      path("fetch_author_blog/", GetAllAuthorBlogView.as_view(), name="fecth_author_blog"),
      path("blog_action/<int:pk>/", BlogActionview.as_view(), name="blog_action"),
      path("like_blog/<int:pk>/", BlogLikeView.as_view(), name="like_blog"),
      path("get_liked_blog/", GetLikedBlog.as_view(), name="liked_blog"),

]
