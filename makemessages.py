import os

import django
from django.core.management import call_command

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "src.django_simple_ordering.settings")
django.setup()

# noinspection SpellCheckingInspection
call_command("makemessages", all=True, verbosity=3)
