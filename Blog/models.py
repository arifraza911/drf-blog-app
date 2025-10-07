from django.db import models
from users.models import MyUser
# Create your models here.



class Blog(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    author = models.ForeignKey(MyUser , on_delete=models.CASCADE)
    image=models.ImageField(upload_to='photos/', null=True , blank=True)
    


    def __str__(self):
        return f"{self.title} - {self.author.name}" 



class Comments(models.Model):
    comment = models.TextField()
    blog =models.ForeignKey(Blog , on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(MyUser, on_delete=models.CASCADE, related_name='comments')
    created_at =models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"Comment by {self.user.name} on {self.blog.title}"
    



class BlogLike(models.Model):
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE, related_name="likes")
    user = models.ForeignKey(MyUser, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("blog", "user")  # ensures one like per user per blog

    def __str__(self):
        return f"{self.user.name} liked {self.blog.title}"
    