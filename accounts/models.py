import secrets
from datetime import timedelta

from django.contrib.auth.models import Group, Permission
from django.db import models
from django.utils import timezone


class Users(models.Model):
    # Username is used during login in this project.
    username = models.CharField(unique=True, max_length=50, verbose_name='Login')

    # Email is unique because we use it for confirmation and password reset.
    email = models.EmailField(unique=True, verbose_name='Email')

    # The hashed password is stored here, so the field needs enough length.
    password = models.CharField(max_length=255, verbose_name='Password')

    # A new account stays unverified until the user clicks the email link.
    is_email_verified = models.BooleanField(default=False)

    # The confirmation token is emailed to the user after registration.
    email_verification_token = models.CharField(max_length=120, blank=True, default='')

    # We keep the send time so the confirmation link can expire.
    email_verification_sent_at = models.DateTimeField(blank=True, null=True)

    # This token is used only for the reset-password flow.
    reset_password_token = models.CharField(max_length=120, blank=True, default='')

    # We also save the reset send time to support expiration.
    reset_password_sent_at = models.DateTimeField(blank=True, null=True)

    # Дар ин field мо role-ҳои корбарро нигоҳ медорем.
    # Django Group барои RBAC (Role Based Access Control) тайёр дода шудааст.
    groups = models.ManyToManyField(
        Group,
        blank=True,
        related_name='account_users',
        verbose_name='Roles',
    )

    # Агар лозим шавад, мо метавонем permission-и иловагиро бевосита ба худи корбар диҳем.
    # Масалан: student аст, аммо муваққатан як иҷозати махсус ҳам дорад.
    user_permissions = models.ManyToManyField(
        Permission,
        blank=True,
        related_name='account_users',
        verbose_name='Extra permissions',
    )

    def __str__(self):
        return self.username

    def get_direct_permissions(self):
        # Permission-ҳое, ки рост ба худи user вобаста шудаанд.
        return {
            f'{permission.content_type.app_label}.{permission.codename}'
            for permission in self.user_permissions.select_related('content_type')
        }

    def get_group_permissions(self):
        # Permission-ҳое, ки user аз role (group) мегирад.
        return {
            f'{permission.content_type.app_label}.{permission.codename}'
            for permission in Permission.objects.filter(group__account_users=self)
            .select_related('content_type')
            .distinct()
        }

    def get_all_permissions(self):
        # Ҳамаи permission-ҳои корбар:
        # 1) permission-и шахсӣ
        # 2) permission-ҳое, ки аз role омадаанд
        return self.get_direct_permissions() | self.get_group_permissions()

    def has_perm(self, permission_name):
        # Ин метод монанди Django User.has_perm() кор мекунад,
        # фақат барои модели Users-и худамон.
        return permission_name in self.get_all_permissions()

    def has_role(self, *role_names):
        # Санҷиш мекунад, ки user дар яке аз role-ҳои фиристодашуда ҳаст ё не.
        return self.groups.filter(name__in=role_names).exists()

    def get_role_names(self):
        # Барои нишон додан дар template ё admin қулай аст.
        return list(self.groups.values_list('name', flat=True))

    def generate_email_verification_token(self):
        # A URL-safe random token is convenient for links sent by email.
        self.email_verification_token = secrets.token_urlsafe(32)
        self.email_verification_sent_at = timezone.now()
        self.save(
            update_fields=['email_verification_token', 'email_verification_sent_at']
        )
        return self.email_verification_token

    def confirm_email(self):
        self.is_email_verified = True
        self.email_verification_token = ''
        self.email_verification_sent_at = None
        self.save(
            update_fields=[
                'is_email_verified',
                'email_verification_token',
                'email_verification_sent_at',
            ]
        )

    def email_verification_token_is_valid(self):
        # The confirmation link works only when the token exists and is fresh.
        if not self.email_verification_token or not self.email_verification_sent_at:
            return False
        return timezone.now() <= self.email_verification_sent_at + timedelta(hours=24)

    def generate_reset_password_token(self):
        # Password reset uses a separate token so the flows stay independent.
        self.reset_password_token = secrets.token_urlsafe(32)
        self.reset_password_sent_at = timezone.now()
        self.save(update_fields=['reset_password_token', 'reset_password_sent_at'])
        return self.reset_password_token

    def clear_reset_password_token(self):
        # Once the password is changed, the reset link must stop working.
        self.reset_password_token = ''
        self.reset_password_sent_at = None
        self.save(update_fields=['reset_password_token', 'reset_password_sent_at'])

    def reset_password_token_is_valid(self):
        # Reset links usually expire faster than confirmation links.
        if not self.reset_password_token or not self.reset_password_sent_at:
            return False
        return timezone.now() <= self.reset_password_sent_at + timedelta(hours=1)
