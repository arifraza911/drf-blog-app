
from django.contrib import admin
from django.urls import path, include
from users.views import *

urlpatterns = [
    path('register/', RegisterUserView.as_view() , name='registration'),
    path('login/', LoginView.as_view(), name='login'),
    path("change_password/", ChangePasswordView.as_view(), name="change_password"),
    path("get_profile/", GetProfileView.as_view(), name="get_profile"),
    path("upload_profile_image/", SetProfileImageView.as_view(), name="upload_profile_image"),
    path('complete_profile_details/', AddProfileDetailsView.as_view(), name='complete_profile_details'),
    path("send_email_otp/", SendEmailOtp.as_view(), name="send_email_otp"),
    path("verify_email_otp/", VerifyEmail.as_view(), name="verify_email_otp"),
    path("send_mobile_otp/", SendMobileOtpView.as_view(), name="send_mobile_otp"),
    path("verify_mobile_otp/", VerifyMobileOtp.as_view(), name="verify_mobile_otp"),

]
