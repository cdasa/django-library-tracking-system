from django.test import TestCase
from rest_framework.test import APIClient, APITestCase
from django.contrib.auth.models import User
from django.utils import timezone
from django.core import mail
from datetime import timedelta
from .models import Author, Book, Member, Loan


# Create your tests here.

# BookViewSetTest
class BookViewSetTest(APITestCase):

# LoanViewSetTest
class LoanViewSetTest(APITestCase):

# celery test
class CeleeryTasksTest(TestCase):