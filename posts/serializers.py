from rest_framework import serializers

from .models import Comment, Post


class PostListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = 'id title author created_at is_published'.split()


class PostDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = '__all__'


class PostValidateSerializer(serializers.ModelSerializer):
    title = serializers.CharField(required=True, min_length=2, max_length=255)
    body = serializers.CharField(required=True, min_length=2)
    is_published = serializers.BooleanField(required=False)

    class Meta:
        model = Post
        fields = 'title body is_published'.split()


class CommentListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = 'id body post author created_at is_approved'.split()


class CommentDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = '__all__'


class CommentValidateSerializer(serializers.ModelSerializer):
    body = serializers.CharField(required=True, min_length=2)

    class Meta:
        model = Comment
        fields = ('body',)
