from rest_framework import views
from django.shortcuts import HttpResponse
from rest_framework.response import Response
from rest_framework import status
from .serializers import *
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from rest_framework.permissions import IsAuthenticated
import random
from django.utils import timezone
from datetime import timedelta
from django.core.mail import send_mail
from decouple import config
from .models import EmailOTP, MobileOTP
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from utils.helpers import *
from django.shortcuts import get_object_or_404



def get_tokens_for_user(user):
    if not user.is_active:
      raise AuthenticationFailed("User is not active")

    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }



class RegisterUserView(views.APIView):
    
    def post(self , req):
        serializer = UserRegistrationSerializer(data = req.data)
        
        phone_number = MyUser.objects.filter(mobile_number =req.data.get('mobile_number'))


        if phone_number.exists():
            return Response({
                "message":"Mobile number allready exist!"
            }, status=status.HTTP_400_BAD_REQUEST)
        

        email = MyUser.objects.filter(email =req.data.get('email'))


        if email.exists():
            return Response({
                "message":"Email allready exist!"
            }, status=status.HTTP_400_BAD_REQUEST)


        serializer.is_valid(raise_exception=True)


        user = serializer.save()
        
        success_email(email=user.email , name=user.name)

    
        return Response({
            "message":"User Created Successfully"
        }, status=status.HTTP_201_CREATED)
    



class LoginView(views.APIView):


    def post(self , req):
        serializer = LoginSerializer(data=req.data)

        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        token = get_tokens_for_user(user=user)
        data ={
            "id":user.id,
            "name":user.name,
            "mobile_number":user.mobile_number,
            "role":user.role,
            "profile_image":user.profile_image or None
        }
        
        return Response({
            "message":"Log in successfull",
            "token":token['access'],
            "data":data
        }, status=status.HTTP_200_OK)




class ChangePasswordView(views.APIView):

    permission_classes =[IsAuthenticated]
    
    def post(self , request):
        user = self.request.user
        serializer = ChangePasswordSerializer(data=request.data, context={"user":user})

        serializer.is_valid(raise_exception=True)

        return Response({
            "message":'Password changes successfully'
        }, status=status.HTTP_200_OK)



class GetProfileView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self , request):
        
        # user = MyUser.objects.filter(user=self.request.user)
        user = MyUser.objects.get(pk=self.request.user.pk)


        serializer = GetProfileSerializer(user)
        
        
        
        return Response({
            "message":"Profile data fetched successfully !",
            "data":serializer.data
        }, status=status.HTTP_200_OK)



class SetProfileImageView(views.APIView):
    permission_classes = [IsAuthenticated]


    def post(self , request):
        user=self.request.user

        serializer = SetProfileImageSerializer(instance=user , data=request.FILES, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({
            "message":"Profile image uploaded successfully"
        }, status=status.HTTP_200_OK)



class AddProfileDetailsView(views.APIView):
    permission_classes= [IsAuthenticated]
    def post(self , request):
        user = self.request.user
        serializer =SetProfileDataSerializer(instance=user , data=request.data, partial=True )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({
            "message":"Profile updated successfully !"
        }, status=status.HTTP_200_OK)


    
class SendEmailOtp(views.APIView):

    def post(self , request):
        serializer = SendOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        otp_obj, created = EmailOTP.objects.get_or_create(email=email)
        otp_obj.generate_otp()
        print("emaillllllllllllllll",email)
        print("otp----------", otp_obj.otp)


        try:
            # send_mail(
            #     subject="Blog Application",
            #     message=f"Your Otp is {otp_obj.otp}",
            #     from_email=config('DEFAULT_FROM_EMAIL'),
            #     recipient_list=[email],
            #     fail_silently=False
            # )
            send_otp_email(email, otp_obj.otp)


        except Exception as e:
            return Response({"error": f"Failed to send email: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


        return Response({
            "message":"OTP send to your email"
        }, status=status.HTTP_200_OK)



class VerifyEmail(views.APIView):

    def post(self, request):
        serializer = VerifyEmailOtpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        otp = serializer.validated_data['otp']

        try:
            otp_obj = EmailOTP.objects.get(email=email)
        except EmailOTP.DoesNotExist:
            return Response({"error": "OTP not found or already used."}, status=status.HTTP_400_BAD_REQUEST)

        # ✅ Check if OTP expired 
        if otp_obj.is_expired():
            otp_obj.delete()
            return Response({"message": "OTP expired. Please request a new one."}, status=status.HTTP_400_BAD_REQUEST)

        # ✅ Check if OTP matches
        if otp_obj.otp != otp:
            return Response({"message": "Invalid OTP."}, status=status.HTTP_400_BAD_REQUEST)

        print("otp object-----------------",otp_obj)
        
        otp_obj.delete()

        return Response({
            "message": "Email verified successfully. You can now log in."
        }, status=status.HTTP_200_OK)
    


class SendMobileOtpView(views.APIView):

    def post(self , request):
        serializer = SendMobileOtpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        mobile = serializer.validated_data["mobile_number"]
        
        otp_obj, created = MobileOTP.objects.get_or_create(mobile_number=mobile)

        otp=otp_obj.generate_otp()

        try:
            send_mobile_otp(mobile_number=mobile , otp=otp_obj.otp)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response({"message": "OTP sent successfully"}, status=status.HTTP_200_OK)



class VerifyMobileOtp(views.APIView):
    def post(self , request):

        serializer = VerifyMobileOtpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        mobile = serializer.validated_data['mobile_number']
        otp=serializer.validated_data['otp']

        try:
            mobile = MobileOTP.objects.get( mobile_number = mobile )

        except MobileOTP.DoesNotExist:
            return Response({
                "message":"Otp expired , request for new one !"
            }, status=status.HTTP_404_NOT_FOUND)
        
        if mobile.is_expired():
            mobile.delete()
            return Response({"message": "OTP expired. Please request a new one."}, status=status.HTTP_400_BAD_REQUEST)
        
        if mobile.otp!=otp:
            return Response({
                "message":"Invalid OTP"
            }, status=status.HTTP_400_BAD_REQUEST)
        

        mobile.delete()

        return Response({
            "message":"Mobile Number verified successfully !"
        }, status=status.HTTP_200_OK)