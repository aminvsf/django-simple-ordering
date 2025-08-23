from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse

from accounts.tests.factories import UserFactory
from books.models import Book


class TestBookChangelistView(TestCase):
    url = reverse("admin:books_book_changelist")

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

    def test_ordering_regenerate_button_is_rendered(self):
        response = self.client.get(self.url)

        self.assertContains(response, "Regenerate Books Ordering")

    def test_ordering_regenerate_button_is_not_rendered_when_user_does_not_have_book_change_permission(
        self,
    ):
        self.user.user_permissions.remove(self.book_change_permission)
        self.user.user_permissions.add(
            Permission.objects.get(
                content_type=self.book_content_type, codename="view_book"
            )
        )

        response = self.client.get(self.url)

        self.assertNotContains(response, "Regenerate Books Ordering")

    def test_no_raw_string_placeholder_is_rendered(self):
        response = self.client.get(self.url)

        self.assertNotContains(response, "%(")
        self.assertNotContains(response, ")s")
