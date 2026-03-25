from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as login_user, logout as logout_user, update_session_auth_hash, get_user_model
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from customDashboard.forms import  UserProfileForm
import random
from datetime import datetime, timedelta
from django.core.mail import send_mail
from django.conf import settings


# Create your views here.


#Intial Dashboard Views 
def createHeroSection(request):
    return render(request, 'dashboard/hero/heroSection.html')


# User login 
def login(request):
    if request.method =="POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login_user(request, user)
            return redirect('createHeroSection')
        else:
            messages.error(request, "Invalid Username or Password")
            return redirect('login')
    return render(request, 'dashboard/login.html')

    
# User Logout 
def logout(request):
    logout_user(request)
    return redirect('login')

# ChangePassword 
@login_required
def changePassword(request):
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():
            user = form.save()

            # IMPORTANT: Keep user logged in after password change
            update_session_auth_hash(request, user)

            messages.success(request, "Your password was updated successfully.")
            return redirect("changePassword")  # or redirect to dashboard

        else:
            messages.error(request, "Please correct the errors below.")

    else:
        form = PasswordChangeForm(request.user)

    return render(request, "dashboard/change_pass.html", {"form": form})


User = get_user_model()

def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get("email")

        try:
            user = User.objects.get(email=email)

            otp = random.randint(100000, 999999)

            request.session['reset_email'] = email
            request.session['reset_otp'] = str(otp)
            request.session['otp_expiry'] = (
                datetime.now() + timedelta(minutes=5)
            ).strftime('%Y-%m-%d %H:%M:%S')

            subject = "Password Reset OTP"
            message = f""" 
                      Hello {user.username},
                      Your OTP is: {otp}
                      Valid for 5 minutes."""

            send_mail(
                subject,
                message,
                settings.EMAIL_HOST_USER,
                [email],
                fail_silently=False,
            )

            messages.success(request, "OTP sent to your email.")
            return redirect('verifyOtp')

        except User.DoesNotExist:
            messages.error(request, "Email not registered.")

    return render(request, "dashboard/forgot_password.html")


def verify_otp(request):
    email = request.session.get('reset_email')
    stored_otp = request.session.get('reset_otp')
    expiry = request.session.get('otp_expiry')

    if not email:
        return redirect('forgotPassword')

    if request.method == "POST":
        entered_otp = request.POST.get("otp")

        if not stored_otp:
            messages.error(request, "Session expired.")
            return redirect('forgotPassword')

        expiry_time = datetime.strptime(expiry, '%Y-%m-%d %H:%M:%S')
        if datetime.now() > expiry_time:
            messages.error(request, "OTP expired.")
            return redirect('forgotPassword')

        if entered_otp == stored_otp:
            return redirect('resetPassword')
        else:
            messages.error(request, "Invalid OTP.")

    return render(request, "dashboard/verify_otp.html", {"email": email})


def reset_password(request):
    email = request.session.get('reset_email')

    if not email:
        return redirect('forgotPassword')

    if request.method == "POST":
        password = request.POST.get("password")
        password2 = request.POST.get("password2")

        if password != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('resetPassword')

        user = User.objects.get(email=email)
        user.set_password(password)
        user.save()

        request.session.flush()

        messages.success(request, "Password reset successful.")
        return redirect('login')

    return render(request, "dashboard/reset_password.html")


# Profile 
@login_required
def viewProfile(request):
    return render(request, 'dashboard/profile/profileView.html', {'user':request.user})


@login_required
def editProfile(request):
    if request.method == "POST":
        form = UserProfileForm(
            request.POST,
            request.FILES,
            instance=request.user
        )

        if form.is_valid():
            form.save()
            return redirect('viewProfile')

    else:
        form = UserProfileForm(instance=request.user)

    return render(request, 'dashboard/profile/editProfile.html', {'form': form})