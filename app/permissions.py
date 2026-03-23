from functools import wraps

from django.contrib import messages
from django.contrib.auth.models import Group, Permission
from django.shortcuts import redirect

from accounts.models import Users



ROLE_PERMISSION_MAP = {
    'Admin': [
        'app.view_authors',
        'app.add_authors',
        'app.change_authors',
        'app.delete_authors',
        'app.view_books',
        'app.add_books',
        'app.change_books',
        'app.delete_books',
        'app.view_book_statistics',
    ],
    'Teacher': [
        'app.view_authors',
        'app.add_authors',
        'app.change_authors',
        'app.view_books',
        'app.add_books',
        'app.change_books',
        'app.view_book_statistics',
    ],
    'Student': [
        'app.view_authors',
        'app.view_books',
    ],
}


def get_logged_in_user(request):
    if hasattr(request, 'current_user'):
        return request.current_user

    user_id = request.session.get('user_id')

    if not user_id:
        request.current_user = None
        return None

    user = (
        Users.objects.filter(id=user_id, is_email_verified=True)
        .prefetch_related(
            'groups',
            'groups__permissions__content_type',
            'user_permissions__content_type',
        )
        .first()
    )

    if not user:
        request.session.flush()

    request.current_user = user
    return user


def assign_role(user, role_name, replace_existing=False):
    role, _ = Group.objects.get_or_create(name=role_name)

    if replace_existing:
        user.groups.set([role])
    else:
        user.groups.add(role)

    return role


def sync_roles_and_permissions():
    for role_name, permission_names in ROLE_PERMISSION_MAP.items():
        role, _ = Group.objects.get_or_create(name=role_name)

        codenames = []
        for permission_name in permission_names:
            parts = permission_name.split('.', 1)
            codename = parts[1]
            codenames.append(codename)

        permissions = Permission.objects.filter(
            content_type__app_label='app',
            codename__in=codenames,
        ).distinct()

        role.permissions.set(permissions)

    student_role = Group.objects.get(name='Student')
    for user in Users.objects.filter(groups__isnull=True).distinct():
        user.groups.add(student_role)


def build_permission_flags(user):
    if not user:
        return {
            'role_names': [],
            'permission_codes': [],
            'can_view_authors': False,
            'can_add_authors': False,
            'can_change_authors': False,
            'can_delete_authors': False,
            'can_view_books': False,
            'can_add_books': False,
            'can_change_books': False,
            'can_delete_books': False,
            'can_view_statistics': False,
            'is_admin': False,
            'is_teacher': False,
            'is_student': False,
        }

    return {
        'role_names': user.get_role_names(),
        'permission_codes': sorted(user.get_all_permissions()),
        'can_view_authors': user.has_perm('app.view_authors'),
        'can_add_authors': user.has_perm('app.add_authors'),
        'can_change_authors': user.has_perm('app.change_authors'),
        'can_delete_authors': user.has_perm('app.delete_authors'),
        'can_view_books': user.has_perm('app.view_books'),
        'can_add_books': user.has_perm('app.add_books'),
        'can_change_books': user.has_perm('app.change_books'),
        'can_delete_books': user.has_perm('app.delete_books'),
        'can_view_statistics': user.has_perm('app.view_book_statistics'),
        'is_admin': user.has_role('Admin'),
        'is_teacher': user.has_role('Teacher'),
        'is_student': user.has_role('Student'),
    }


def session_login_required(view_func):
    # Ин decorator танҳо login-ро месанҷад.
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user = get_logged_in_user(request)

        if not user:
            messages.error(request, 'Аввал ба система ворид шавед.')
            return redirect('login')

        return view_func(request, *args, **kwargs)

    return wrapper


def permission_required(permission_name):
    # Ин decorator built-in Django permission-ро месанҷад.
    # Мисол: @permission_required('app.add_books')
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user = get_logged_in_user(request)

            if not user:
                messages.error(request, 'Аввал ба система ворид шавед.')
                return redirect('login')

            if not user.has_perm(permission_name):
                messages.error(request, 'Шумо барои ин амал permission надоред.')
                return redirect('home')

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


def role_required(*role_names):
    # Ин decorator RBAC-ро нишон медиҳад.
    # Яъне санҷида мешавад, ки user дар кадом role ҳаст.
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user = get_logged_in_user(request)

            if not user:
                messages.error(request, 'Аввал ба система ворид шавед.')
                return redirect('login')

            if not user.has_role(*role_names):
                messages.error(
                    request,
                    'Ин амал танҳо барои role-и муайян иҷозат аст.',
                )
                return redirect('home')

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator
