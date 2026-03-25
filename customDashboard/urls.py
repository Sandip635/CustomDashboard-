from django.urls import path 
from .views import *

urlpatterns=[
   
   #Intial Dashboard direct 
   path('createHeroSection', createHeroSection, name="createHeroSection"),



    # User login and logout
    path('', login, name="login"),
    path('logout/', logout, name="logout"), 
    
    # Password Change and Forgot Password
    path("changePassword/", changePassword, name="changePassword"),
    path('forgotPassword/', forgot_password, name="forgotPassword"),
    path('verifyOtp/', verify_otp, name="verifyOtp"),
    path('resetPassword/', reset_password, name="resetPassword"),

    #Profile
    path('viewProfile/',viewProfile, name="viewProfile"),
    path('editProfile/',editProfile, name="editProfile"),
]