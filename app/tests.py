from django.contrib.auth.hashers import make_password
from django.test import TestCase
from django.urls import reverse

from accounts.models import Users

from .models import Authors, Books
from .permissions import assign_role, sync_roles_and_permissions


class PermissionCrudTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # Test database дар аввал role ва permission-ҳоро омода мекунад.
        sync_roles_and_permissions()

        cls.author = Authors.objects.create(name='Ahmad Donish')
        cls.book = Books.objects.create(
            title='Django Basics',
            price='100.00',
            author=cls.author,
        )

    def create_user_with_role(self, username, role_name):
        user = Users.objects.create(
            username=username,
            email=f'{username}@example.com',
            password=make_password('StrongPass123!'),
            is_email_verified=True,
        )
        assign_role(user, role_name, replace_existing=True)
        return user

    def login_as(self, user):
        session = self.client.session
        session['user_id'] = user.id
        session['username'] = user.username
        session.save()

    def test_student_can_only_view_crud_pages(self):
        student = self.create_user_with_role('student-role', 'Student')
        self.login_as(student)

        authors_response = self.client.get(reverse('author_list'))
        create_response = self.client.get(reverse('author_create'))
        books_response = self.client.get(reverse('book_list'))

        self.assertEqual(authors_response.status_code, 200)
        self.assertEqual(books_response.status_code, 200)
        self.assertRedirects(create_response, reverse('home'))

    def test_teacher_can_create_author_but_cannot_delete_author(self):
        teacher = self.create_user_with_role('teacher-role', 'Teacher')
        self.login_as(teacher)

        create_response = self.client.post(
            reverse('author_create'),
            {'name': 'Sadriddin Ayni'},
        )
        delete_response = self.client.get(reverse('author_delete', args=[self.author.id]))

        self.assertRedirects(create_response, reverse('author_list'))
        self.assertTrue(Authors.objects.filter(name='Sadriddin Ayni').exists())
        self.assertRedirects(delete_response, reverse('home'))

    def test_admin_can_delete_book(self):
        admin_user = self.create_user_with_role('admin-role', 'Admin')
        self.login_as(admin_user)

        response = self.client.post(reverse('book_delete', args=[self.book.id]))

        self.assertRedirects(response, reverse('book_list'))
        self.assertFalse(Books.objects.filter(id=self.book.id).exists())

    def test_dashboard_statistics_needs_custom_permission(self):
        student = self.create_user_with_role('student-stats', 'Student')
        self.login_as(student)
        student_response = self.client.get(reverse('home'))

        self.client.logout()

        teacher = self.create_user_with_role('teacher-stats', 'Teacher')
        self.login_as(teacher)
        teacher_response = self.client.get(reverse('home'))

        self.assertContains(student_response, 'statistics надорад')
        self.assertContains(teacher_response, 'Average price of filtered books')
