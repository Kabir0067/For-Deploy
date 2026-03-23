from django.urls import path

from .views import (
    change_password,
    confirm_email,
    email_confirmation_sent,
    forgot_password,
    login_view,
    logout_view,
    registrations,
    reset_password,
)


urlpatterns = [
    path('', login_view, name='login'),
    path('register/', registrations, name='register'),
    path('logout/', logout_view, name='logout'),
    path('email-confirmation-sent/', email_confirmation_sent, name='email_confirmation_sent'),
    path('confirm-email/<str:token>/', confirm_email, name='confirm_email'),
    path('forgot-password/', forgot_password, name='forgot_password'),
    path('reset-password/<str:token>/', reset_password, name='reset_password'),
    path('change-password/', change_password, name='change_password'),
]
