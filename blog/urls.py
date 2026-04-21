from django.contrib import admin
from django.urls import include, path

from posts.views import CommentDetailAPIView
from . import swagger

urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/v1/posts/', include('posts.urls')),
    path('api/v1/comments/<int:id>/', CommentDetailAPIView.as_view()),
    path('api/v1/users/', include('users.urls')),
] + swagger.urlpatterns
