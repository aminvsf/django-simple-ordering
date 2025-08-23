from django.contrib import admin
from django_simple_ordering import SimpleOrderingModelAdminMixin

from books.models import Book


@admin.register(Book)
class BookAdmin(SimpleOrderingModelAdminMixin, admin.ModelAdmin):
    pass
