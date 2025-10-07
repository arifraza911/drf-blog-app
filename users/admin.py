from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import ReadOnlyPasswordHashField
from django import forms
from .models import MyUser,EmailOTP, MobileOTP



class UserCreationForm(forms.ModelForm):
    """A form for creating new users. Includes all required fields and repeated password."""
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput)

    class Meta:
        model = MyUser
        fields = ('email', 'name', 'mobile_number', 'date_of_birth', 'role')

    def clean_password2(self):
        # Check that the two password entries match
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don't match")
        return password2

    def save(self, commit=True):
        # Save the provided password in hashed format
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user



class UserChangeForm(forms.ModelForm):
    """A form for updating users. Includes all fields but replaces password field with admin hash display."""
    password = ReadOnlyPasswordHashField()

    class Meta:
        model = MyUser
        fields = ('email', 'password', 'name', 'mobile_number', 'date_of_birth', 'role', 'profile_image', 'is_active', 'is_admin')


class UserAdmin(BaseUserAdmin):
    form = UserChangeForm
    add_form = UserCreationForm

    list_display = ['email', 'name', 'mobile_number', 'role', 'is_admin','is_active']
    list_filter = ['is_admin', 'role']
    fieldsets = [
        (None, {'fields': ['email', 'password']}),
        ('Personal info', {'fields': ['name', 'mobile_number', 'date_of_birth', 'role', 'profile_image', "is_active"]}),
        ('Permissions', {'fields': ['is_admin']}),
    ]

    add_fieldsets = [
        (None, {
            'classes': ['wide'],
            'fields': ['email', 'name', 'mobile_number', 'date_of_birth', 'role', 'profile_image', 'password1', 'password2'],
        }),
    ]

    search_fields = ['email', 'name', 'mobile_number']
    ordering = ['email']
    filter_horizontal = []


# Register the admin
admin.site.register(MyUser, UserAdmin)

admin.site.register(EmailOTP)
admin.site.register(MobileOTP)
