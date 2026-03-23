from django.conf import settings
from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.urls import reverse

from app.permissions import assign_role, get_logged_in_user

from .models import Users


def send_confirmation_email(request, user):
    token = user.generate_email_verification_token()

    confirmation_url = request.build_absolute_uri(
        reverse('confirm_email', args=[token])
    )

    message = (
        f'Hello {user.username},\n\n'
        'Thank you for registering.\n'
        'Open the link below to confirm your email:\n'
        f'{confirmation_url}\n\n'
        'This confirmation link works for 24 hours.'
    )

    send_mail(
        subject='Confirm your email',
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


def send_reset_password_email(request, user):
    token = user.generate_reset_password_token()

    reset_url = request.build_absolute_uri(reverse('reset_password', args=[token]))

    message = (
        f'Hello {user.username},\n\n'
        'We received a request to reset your password.\n'
        'Open the link below to create a new password:\n'
        f'{reset_url}\n\n'
        'This reset link works for 1 hour.'
    )

    send_mail(
        subject='Reset your password',
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


def registrations(request):
    if get_logged_in_user(request):
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if not username or not email or not password or not confirm_password:
            messages.error(request, 'All fields are required.')

        elif password != confirm_password:
            messages.error(request, 'Passwords do not match.')

        elif Users.objects.filter(username=username).exists():
            messages.error(request, 'This username already exists.')

        else:
            existing_email_user = Users.objects.filter(email=email).first()

            if existing_email_user and existing_email_user.is_email_verified:
                messages.error(request, 'This email is already registered.')
            else:
                try:
                    validate_password(password, user=Users(username=username, email=email))
                except ValidationError as error:
                    for message in error.messages:
                        messages.error(request, message)
                else:

                    if existing_email_user:
                        existing_email_user.username = username
                        existing_email_user.password = make_password(password)
                        existing_email_user.save(update_fields=['username', 'password'])

                        # Агар role ҳанӯз насохта бошад, user-ро Student мекунем.
                        if not existing_email_user.groups.exists():
                            assign_role(existing_email_user, 'Student')

                        send_confirmation_email(request, existing_email_user)
                    else:
                        user = Users.objects.create(
                            username=username,
                            email=email,
                            password=make_password(password),
                        )

                        # Роҳи содда барои lecture:
                        # ҳар user-и нав аз role-и Student оғоз мекунад.
                        assign_role(user, 'Student')

                        send_confirmation_email(request, user)

                    messages.success(
                        request,
                        'Registration completed. Please confirm your email before login.',
                    )
                    return redirect('email_confirmation_sent')

    return render(request, 'register.html')


def email_confirmation_sent(request):
    return render(request, 'email_confirmation_sent.html')


def confirm_email(request, token):
    user = Users.objects.filter(email_verification_token=token).first()

    if not user:
        messages.error(request, 'This confirmation link is invalid.')
        return redirect('login')

    if not user.email_verification_token_is_valid():
        send_confirmation_email(request, user)
        messages.info(
            request,
            'The old confirmation link expired. A new confirmation email was sent.',
        )
        return redirect('email_confirmation_sent')

    user.confirm_email()
    messages.success(request, 'Your email was confirmed. You can now log in.')
    return redirect('login')


def login_view(request):
    if get_logged_in_user(request):
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = Users.objects.filter(username=username).first()

        if not user:
            messages.error(request, 'Username not found.')

        elif not check_password(password, user.password):
            messages.error(request, 'Password is incorrect.')

        elif not user.is_email_verified:
            send_confirmation_email(request, user)
            messages.error(
                request,
                'Please confirm your email first. We sent a new confirmation email.',
            )

        else:
            request.session['user_id'] = user.id
            request.session['username'] = user.username
            messages.success(request, 'Login successful.')
            return redirect('home')

    return render(request, 'login.html')


def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()

        user = Users.objects.filter(email=email, is_email_verified=True).first()

        if user:
            send_reset_password_email(request, user)

        messages.success(
            request,
            'If the email exists, a password reset link has been sent.',
        )
        return redirect('forgot_password')

    return render(request, 'forgot_password.html')


def reset_password(request, token):
    user = Users.objects.filter(reset_password_token=token).first()

    if not user or not user.reset_password_token_is_valid():
        if user:
            user.clear_reset_password_token()
        messages.error(request, 'This reset link is invalid or expired.')
        return redirect('forgot_password')

    if request.method == 'POST':
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
        else:
            try:
                validate_password(password, user=user)
            except ValidationError as error:
                for message in error.messages:
                    messages.error(request, message)
            else:
                user.password = make_password(password)
                user.save(update_fields=['password'])

                user.clear_reset_password_token()

                messages.success(request, 'Your password has been reset. Please log in.')
                return redirect('login')

    return render(request, 'reset_password.html')


def change_password(request):
    current_user = get_logged_in_user(request)

    if not current_user:
        messages.error(request, 'Please log in first.')
        return redirect('login')

    if request.method == 'POST':
        old_password = request.POST.get('old_password', '')
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if not check_password(old_password, current_user.password):
            messages.error(request, 'Your current password is incorrect.')

        elif new_password != confirm_password:
            messages.error(request, 'New passwords do not match.')

        else:
            try:
                validate_password(new_password, user=current_user)
            except ValidationError as error:
                for message in error.messages:
                    messages.error(request, message)
            else:
                current_user.password = make_password(new_password)
                current_user.save(update_fields=['password'])
                messages.success(request, 'Your password was changed successfully.')
                return redirect('home')

    return render(request, 'change_password.html')


def logout_view(request):
    request.session.flush()
    messages.info(request, 'You have been logged out.')
    return redirect('login')
