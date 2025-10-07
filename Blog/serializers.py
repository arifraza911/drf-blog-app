from rest_framework import serializers
from Blog.models import *
from users.models import MyUser



class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model=MyUser
        fields=["id", "name", "email", "profile_image"]



class CommentSerializer(serializers.ModelSerializer):
    user_name = serializers.SerializerMethodField()

    class Meta:
        model=Comments
        fields=['comment', 'id', 'user_name', 'created_at']

    def get_user_name(self, obj):
        print(obj)
        return obj.user.name




class BlogSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    comments = CommentSerializer(many=True , read_only=True)
    
    print("author=-",comments)

    # authorname=serializers.SerializerMethodField()

    class Meta:
        model=Blog
        fields = ["id", "title", "content", "image", "created_at", "updated_at", "author", "comments", "likes" ]
        extra_kwargs={"author":{"read_only":True}, "blog_count":{"read_only":True}}


    def create(self, validated_data):

        user = self.context.get('user')
        if user.role=="user":
            raise serializers.ValidationError({"message":"Only authors are allowed to create blogs."})
        
        validated_data['author'] = user
        return super().create(validated_data)
    

   
    # def get_authorname(self , obj):
    #     print("author--------",obj)
    #     return obj.author.name








class CreateCommentSerializer(serializers.ModelSerializer):

    class Meta:
        model=Comments
        fields="__all__"
        extra_kwargs={"user":{"read_only":True}}

    # def create(self, validated_data):
    #     user = self.context.get('user')
    #     print("self--------------",user)
    #     validated_data["user"]=user

    #     print("validated----",validated_data)
    #     return super().create(validated_data)

class BlogLikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogLike
        fields = ["blog", "user"]

    def create(self, validated_data):
        # Will automatically raise IntegrityError if user already liked
        return super().create(validated_data)
