from rest_framework import serializers
from .models import MyUser
from django.contrib.auth import authenticate
from django.contrib.auth.hashers import check_password
from Blog.models import Blog
from django.utils import timezone
import random




class UserRegistrationSerializer(serializers.ModelSerializer):

    class Meta:
        model = MyUser
        fields = ['name', 'email', 'date_of_birth', 'mobile_number', 'role', 'profile_image',  'is_email_verified']
        extra_kwargs = {
            'password': {'write_only': True},
            "is_email_verified":{"required":True}
        }


    # def validate(self, attrs):
    #     password = attrs.get('password')
    #     password2 = attrs.get('password2')

    #     if password != password2:
    #         raise serializers.ValidationError({"message": "Passwords do not match."})
    #     return attrs

    def create(self, validated_data):
        # Remove password2 from validated_data
        validated_data.pop('password2', None)
        role = validated_data.get('role', 'user')
        
        user = MyUser.objects.create_user(
            name=validated_data["name"],
            email=validated_data["email"],
            mobile_number=validated_data['mobile_number'],
            profile_image=validated_data.get('profile_image'),
            date_of_birth=validated_data['date_of_birth'],
            is_email_verified = validated_data['is_email_verified'],
            role=role,
            password="12345@Ar"
        )
        return user



class LoginSerializer(serializers.Serializer):

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        
        email = attrs['email']
        password = attrs['password']
 
        print("email--------",email)
        print("password---------",password)
        
        if not email and password:
            raise serializers.ValidationError({"message":"Email and password  are required"})
        

        if email and password:
            user = authenticate(email=email, password=password)
            print("user-------------",user)

            if not user:
                raise serializers.ValidationError({"message":"Invalid credentials"})
        user.last_login=timezone.now()
        user.save()

        print(timezone.now())
        attrs['user'] =user
        print("attribute----------",user.last_login )

        return attrs
    


class ChangePasswordSerializer(serializers.Serializer):
    old_password=serializers.CharField()
    password = serializers.CharField()
    password2 = serializers.CharField()



    def validate(self, attrs):
        old_password = attrs['old_password']
        password = attrs['password']
        password2 = attrs['password2']

        user = self.context.get("user")
        print("user---------------",user)

        if not check_password(old_password , user.password):
            raise serializers.ValidationError({"message" :"Old password doesn't match"})
        
        if password!=password2:
            raise serializers.ValidationError({"message":"Password doesn't match"})
        
        user.set_password(password)
        user.save()

        return attrs
    


class GetProfileSerializer(serializers.ModelSerializer):

    blogs_count = serializers.SerializerMethodField()

    class Meta:
        model=MyUser
        fields=['id','email',"mobile_number", 'name', 'date_of_birth', 'role', 'created_at', 'bio', 'company', 'designation', 'website', 'city', 'interests', 'available_for_freelance','profile_image', 'blogs_count']
        extra_kwargs={"blogs_count":{"read_only":True}}



    def get_blogs_count(self, obj):
        return Blog.objects.filter(author=obj).count()



class SetProfileDataSerializer(serializers.ModelSerializer):
    class Meta:
        model=MyUser
        fields="__all__"


    def update(self, instance, validated_data):
        return super().update(instance, validated_data)



class SetProfileImageSerializer(serializers.ModelSerializer):

    class Meta:
        model=MyUser
        fields=["profile_image"]



    def update(self, instance, validated_data):

        image = validated_data.get('profile_image')


        if not image:
            raise serializers.ValidationError({
                "message":"Image not found"
            })
        

        instance.profile_image=image
        instance.save()
        return instance
    



class SendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()



class VerifyEmailOtpSerializer(serializers.Serializer):
    otp = serializers.CharField()
    email = serializers.EmailField()





class SendMobileOtpSerializer(serializers.Serializer):
    mobile_number = serializers.CharField()



class VerifyMobileOtpSerializer(serializers.Serializer):
    mobile_number = serializers.CharField()
    otp = serializers.CharField()

    