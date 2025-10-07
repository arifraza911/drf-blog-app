from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.views import APIView
from Blog.models import *
from Blog.serializers import *
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import filters



# Create your views here.



class BlogView(generics.ListAPIView):
    queryset = Blog.objects.all()
    serializer_class= BlogSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['title','content']



class GetAllAuthorBlogView(generics.ListAPIView):
    

    queryset=Blog.objects.all()
    serializer_class = BlogSerializer
    permission_classes=[IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Blog.objects.filter(author= user)
    
   
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        blog_count = queryset.count()
        return Response({
            "message": "Blogs fetched successfully",
            "total_blogs": blog_count,
            "blogs": serializer.data
        }, status=status.HTTP_200_OK)
    
      

# class GetAllAuthorBlogView(APIView):


#     def get(self , request):
#         user = self.request.user
#         blogs = Blog.objects.filter(author=user)
#         serializer = BlogSerializer(blogs, many=True)
#         blog_count=blogs.count()
        

#         return Response({
#             "message":"Blogs retrieved successfully",
#             "blogs_count":blog_count,
#             "data":serializer.data
#         }, status=status.HTTP_200_OK)



class CreateBlogView(APIView):

    permission_classes=[IsAuthenticated]
    def post(self , request):
        user = self.request.user
        print("user------------",user.role)


        serializer = BlogSerializer(data = request.data , context={"user":user})
        
        serializer.is_valid(raise_exception=True)
        serializer.save()


        return Response({
            "message":'Blog Created Successfully'
        }, status=status.HTTP_201_CREATED)
        


class CreateCommentView(APIView):
    permission_classes=[IsAuthenticated]

    def post(self , request):
        user = self.request.user
        serializer = CreateCommentSerializer(data=request.data, context={"user":user})
       
        serializer.is_valid(raise_exception=True)
        serializer.save(user=user)
        return Response({
            "message":"Comment created successfully",
            "data":serializer.data
        }, status=status.HTTP_201_CREATED)
        


class BlogActionview(generics.RetrieveUpdateDestroyAPIView):
    queryset = Blog.objects.all()
    serializer_class=BlogSerializer
    permission_classes=[IsAuthenticated]


class BlogLikeView(APIView):
    
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        user = request.user
        try:
            blog = Blog.objects.get(pk=pk)
        except Blog.DoesNotExist:
            return Response({"message": "Blog not found"}, status=status.HTTP_404_NOT_FOUND)

        existing_like = BlogLike.objects.filter(blog=blog, user=user).first()
        if existing_like:
            existing_like.delete()
            return Response({
                "message": "Like removed",
                "likes_count": blog.likes.count()
            }, status=status.HTTP_200_OK)
        else:
            BlogLike.objects.create(blog=blog, user=user)
            return Response({
                "message": "Blog liked successfully",
                "likes_count": blog.likes.count()
            }, status=status.HTTP_200_OK)



class GetLikedBlog(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        
        # Step 1: Get all BlogLike entries by this user
        liked_blogs_qs = BlogLike.objects.filter(user=user)
        

        #  Step 2: Get all the actual Blog objects liked by this user
        liked_blogs = Blog.objects.filter(id__in = liked_blogs_qs.values_list('blog_id', flat=True))

        # Step 3: Serialize the blog objects
        serializer = BlogSerializer(liked_blogs, many=True)

        return Response({
            "message": "Liked blogs retrieved successfully",
            "data": serializer.data
        }, status=status.HTTP_200_OK)