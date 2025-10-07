from django.contrib import admin
from .models import Blog, Comments, BlogLike

# Register your models here.



admin.site.register(Comments)
admin.site.register(Blog)
admin.site.register(BlogLike)
