from django.db import models
from django.contrib.auth.models import BaseUserManager, AbstractBaseUser
from django.utils import timezone
from datetime import timedelta
import random
from django.core.validators import RegexValidator


class MyUserManager(BaseUserManager):
    def create_user(
        self,
        email,
        date_of_birth,
        name,
        role='user',
        mobile_number=None,
        is_email_verified=False,
        profile_image=None,
        password=None,
        is_active=False
    ):
        """
        Creates and saves a User with the given email, date_of_birth, name, role, and password.
        """
        if not email:
            raise ValueError("Users must have an email address")

        if not mobile_number:
            raise ValueError("Users must have a mobile number")

        user = self.model(
            email=self.normalize_email(email),
            date_of_birth=date_of_birth,
            name=name,
            mobile_number=mobile_number,
            profile_image=profile_image,
            role=role,
            is_email_verified=is_email_verified,
        )
        

        user.is_active=True
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        email,
        name,
        mobile_number,
        date_of_birth,
        password=None,
        is_email_verified=True,
        is_active=True  # superuser always active
    ):
        """
        Creates and saves a superuser with all required fields.
        """
        user = self.create_user(
            email=email,
            name=name,
            mobile_number=mobile_number,
            date_of_birth=date_of_birth,
            role='author',
            profile_image=None,
            password=password,
            is_email_verified=is_email_verified,
        )

        user.is_active=True
        user.is_admin = True
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user




class MyUser(AbstractBaseUser):
    ROLE_CHOICES = (
        ('author', 'Author'),
        ('user', 'User'),
    )


    validate_mobile = RegexValidator(
        regex=r'^[6-9]\d{9}$',
        message="Please enter valid 10 digit mobile number "
    )


    email = models.EmailField(verbose_name="email address", max_length=255, unique=True)
    date_of_birth = models.DateField()
    
    name = models.CharField(max_length=100)
    mobile_number = models.CharField( validators=[validate_mobile],max_length=12, unique=True, help_text="Enter a 10-digit mobile number (e.g., 9876543210)")
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="user")
    profile_image = models.ImageField(upload_to='photos/', null=True, blank=True)
    
    is_active = models.BooleanField(default=False)  # inactive until OTP verified
    is_staff = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # more fields
    bio = models.TextField(null=True, blank=True)
    designation = models.CharField(max_length=255, blank=True, null=True)
    company = models.CharField(max_length=255, blank=True, null=True)
    website = models.CharField(max_length=100, null=True, blank=True)
    city = models.CharField(max_length=150, blank=True, null=True)
    interests = models.CharField(max_length=255, blank=True, null=True)
    available_for_freelance = models.BooleanField(default=False, blank=True, null=True)

    objects = MyUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "mobile_number", "date_of_birth"]

    def __str__(self):
        return f"{self.name} ({self.email})"

    # Permissions
    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True



class EmailOTP(models.Model):
    email = models.EmailField(unique=True)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def generate_otp(self):
        self.otp = str(random.randint(100000, 999999))
        self.created_at = timezone.now()
        self.save()

    def is_expired(self):
        return timezone.now() > self.created_at + timedelta(minutes=5)

    def __str__(self):
        return f"OTP for {self.email}: {self.otp}"



class MobileOTP(models.Model):
    mobile_number = models.CharField(max_length=12, unique=True)
    otp = models.CharField(max_length=6 , unique=True)
    created_at = models.DateTimeField(auto_now_add=True)



    def generate_otp(self):
        self.otp = str(random.randint(100000, 999999))
        self.save()


    def is_expired(self):
        return timezone.now()>self.created_at + timedelta(days=5)
    

    def __str__(self):
        return f"OTP for {self.mobile_number}: {self.otp}"


