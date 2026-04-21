from django.db.models import Q
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Comment, Post
from .serializers import (
    CommentDetailSerializer,
    CommentListSerializer,
    CommentValidateSerializer,
    PostDetailSerializer,
    PostListSerializer,
    PostValidateSerializer,
)


class CustomPagination(PageNumberPagination):
    page_size = 5

    def get_paginated_response(self, data):
        return Response({
            'total': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data,
        })


def get_post(post_id):
    try:
        return Post.objects.select_related('author').get(id=post_id)
    except Post.DoesNotExist:
        return None


def get_comment(comment_id):
    try:
        return Comment.objects.select_related('author', 'post', 'post__author').get(id=comment_id)
    except Comment.DoesNotExist:
        return None


def can_view_post(request, post):
    return post.is_published or (request.user.is_authenticated and request.user == post.author)


def can_view_comment(request, comment):
    if comment.post.is_published and comment.is_approved:
        return True

    if not request.user.is_authenticated:
        return False

    return request.user == comment.author or request.user == comment.post.author


class PostListAPIView(APIView):
    def get(self, request):
        posts = Post.objects.select_related('author')

        if request.user.is_authenticated:
            posts = posts.filter(Q(is_published=True) | Q(author=request.user)).distinct()
        else:
            posts = posts.filter(is_published=True)
        posts = posts.order_by('-created_at')

        paginator = CustomPagination()
        page = paginator.paginate_queryset(posts, request)
        data = PostListSerializer(page, many=True).data
        return paginator.get_paginated_response(data)

    @swagger_auto_schema(request_body=PostValidateSerializer)
    def post(self, request):
        if not request.user.is_authenticated:
            return Response(status=status.HTTP_401_UNAUTHORIZED)

        serializer = PostValidateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST,
                            data=serializer.errors)

        post = Post.objects.create(
            author=request.user,
            title=serializer.validated_data.get('title'),
            body=serializer.validated_data.get('body'),
            is_published=serializer.validated_data.get('is_published', False),
        )
        return Response(status=status.HTTP_201_CREATED,
                        data=PostDetailSerializer(post).data)


class PostDetailAPIView(APIView):
    def get(self, request, id):
        post = get_post(id)
        if post is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        if can_view_post(request, post):
            return Response(data=PostDetailSerializer(post).data)

        return Response(status=status.HTTP_404_NOT_FOUND)

    @swagger_auto_schema(request_body=PostValidateSerializer)
    def put(self, request, id):
        post = get_post(id)
        if post is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        if not request.user.is_authenticated:
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        if request.user != post.author:
            return Response(status=status.HTTP_403_FORBIDDEN)

        serializer = PostValidateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST,
                            data=serializer.errors)

        post.title = serializer.validated_data.get('title')
        post.body = serializer.validated_data.get('body')
        post.is_published = serializer.validated_data.get('is_published', post.is_published)
        post.save()
        return Response(status=status.HTTP_200_OK,
                        data=PostDetailSerializer(post).data)

    def delete(self, request, id):
        post = get_post(id)
        if post is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        if not request.user.is_authenticated:
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        if request.user != post.author:
            return Response(status=status.HTTP_403_FORBIDDEN)

        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PostCommentsAPIView(APIView):
    def get(self, request, id):
        post = get_post(id)
        if post is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        if not can_view_post(request, post):
            return Response(status=status.HTTP_404_NOT_FOUND)

        comments = Comment.objects.select_related('author', 'post').filter(post=post)
        if post.is_published:
            if request.user.is_authenticated and request.user != post.author:
                comments = comments.filter(Q(is_approved=True) | Q(author=request.user))
            elif not request.user.is_authenticated:
                comments = comments.filter(is_approved=True)

        comments = comments.order_by('-created_at')
        data = CommentListSerializer(comments, many=True).data
        return Response(data=data, status=status.HTTP_200_OK)

    @swagger_auto_schema(request_body=CommentValidateSerializer)
    def post(self, request, id):
        post = get_post(id)
        if post is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        if not request.user.is_authenticated:
            return Response(status=status.HTTP_401_UNAUTHORIZED)

        if not post.is_published and request.user != post.author:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = CommentValidateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST,
                            data=serializer.errors)

        comment = Comment.objects.create(
            post=post,
            author=request.user,
            body=serializer.validated_data.get('body'),
            is_approved=True,
        )
        return Response(status=status.HTTP_201_CREATED,
                        data=CommentDetailSerializer(comment).data)


class CommentDetailAPIView(APIView):
    def get(self, request, id):
        comment = get_comment(id)
        if comment is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        if can_view_comment(request, comment):
            return Response(data=CommentDetailSerializer(comment).data)

        return Response(status=status.HTTP_404_NOT_FOUND)

    @swagger_auto_schema(request_body=CommentValidateSerializer)
    def put(self, request, id):
        comment = get_comment(id)
        if comment is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        if not request.user.is_authenticated:
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        if request.user != comment.author:
            return Response(status=status.HTTP_403_FORBIDDEN)

        serializer = CommentValidateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST,
                            data=serializer.errors)

        comment.body = serializer.validated_data.get('body')
        comment.save()
        return Response(status=status.HTTP_200_OK,
                        data=CommentDetailSerializer(comment).data)

    def delete(self, request, id):
        comment = get_comment(id)
        if comment is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        if not request.user.is_authenticated:
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        if request.user != comment.author:
            return Response(status=status.HTTP_403_FORBIDDEN)

        comment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
