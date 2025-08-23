from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse

from accounts.tests.factories import UserFactory
from books.models import Book
from books.tests.factories import BookFactory


class TestBookRegenerateOrderingView(TestCase):
    url = reverse("admin:books_book_regenerate_ordering")
    login_redirect_url = reverse("admin:login", query={"next": url})
    changelist_url = reverse("admin:books_book_changelist")

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.book_content_type = ContentType.objects.get_for_model(Book)
        cls.book_change_permission = Permission.objects.get(
            content_type=cls.book_content_type, codename="change_book"
        )

    def setUp(self):
        super().setUp()

        self.user = UserFactory.create(is_staff=True)
        self.user.user_permissions.add(self.book_change_permission)
        self.client.force_login(self.user)

    def test_confirmation_page_works(self):
        response = self.client.get(self.url)

        self.assertContains(response, "Regenerate Books Ordering")
        self.assertTemplateUsed(
            "django_simple_ordering/admin/ordering_regenerate_confirmation.html"
        )

    def test_ordering_regenerate_works(self):
        book_1 = BookFactory.create(ordering=1)
        book_2 = BookFactory.create(ordering=5)
        book_3 = BookFactory.create(ordering=120)

        response = self.client.post(self.url)

        self.assertRedirects(response, self.changelist_url)

        book_1.refresh_from_db()
        self.assertEqual(book_1.ordering, 100)
        book_2.refresh_from_db()
        self.assertEqual(book_2.ordering, 200)
        book_3.refresh_from_db()
        self.assertEqual(book_3.ordering, 300)

    def test_books_with_null_ordering_are_excluded_from_ordering_regenerate(self):
        book = BookFactory.create(ordering=None)

        response = self.client.post(self.url)

        self.assertRedirects(response, self.changelist_url)

        book.refresh_from_db()
        self.assertIsNone(book.ordering)

    def test_authentication_is_required(self):
        self.client.logout()

        for method in ("GET", "POST"):
            with self.subTest(method=method):
                response = getattr(self.client, method.lower())(self.url)

                self.assertRedirects(response, self.login_redirect_url)

    def test_staff_user_is_required(self):
        self.user.is_staff = False
        self.user.save(update_fields=("is_staff",))

        for method in ("GET", "POST"):
            with self.subTest(method=method):
                response = getattr(self.client, method.lower())(self.url)

                self.assertRedirects(response, self.login_redirect_url)

    def test_book_change_permission_is_required(self):
        self.user.user_permissions.remove(self.book_change_permission)

        for method in ("GET", "POST"):
            with self.subTest(method=method):
                response = getattr(self.client, method.lower())(self.url)

                self.assertEqual(response.status_code, 403)

    def test_http_method_not_allowed_error_is_returned_when_using_disallowed_http_method(
        self,
    ):
        for method in ("PUT", "PATCH", "DELETE"):
            with self.subTest(method=method):
                response = getattr(self.client, method.lower())(self.url)

                self.assertEqual(response.status_code, 405)

    def test_no_raw_string_placeholder_is_rendered(self):
        response = self.client.get(self.url)

        self.assertNotContains(response, "%(")
        self.assertNotContains(response, ")s")
