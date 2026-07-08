from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from .models import Book, Profile


class SignupTests(TestCase):
    def test_signup_creates_user_and_profile(self):
        response = self.client.post('/signup', {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123',
            'password2': 'testpass123',
        })
        self.assertTrue(User.objects.filter(username='testuser').exists())
        user = User.objects.get(username='testuser')
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_signup_fails_on_password_mismatch(self):
        response = self.client.post('/signup', {
            'username': 'baduser',
            'email': 'bad@example.com',
            'password': 'pass1',
            'password2': 'pass2',
        })
        self.assertFalse(User.objects.filter(username='baduser').exists())


class SigninTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='signinuser', password='mypassword')
        Profile.objects.create(user=self.user, id_user=self.user.id)

    def test_signin_success(self):
        response = self.client.post('/signin', {
            'username': 'signinuser',
            'password': 'mypassword',
        })
        self.assertEqual(response.status_code, 302)  # redirect on success

    def test_signin_wrong_password(self):
        response = self.client.post('/signin', {
            'username': 'signinuser',
            'password': 'wrongpassword',
        })
        # should redirect back to signin with an error message, not log in
        self.assertRedirects(response, '/signin')


class BookSearchTests(TestCase):
    def setUp(self):
        Book.objects.create(bookTitle="Dune", bookAuthors="Frank Herbert", bookDesc="Sci-fi epic")
        Book.objects.create(bookTitle="1984", bookAuthors="George Orwell", bookDesc="Dystopian novel")

    def test_search_by_title(self):
        response = self.client.get('/books', {'q': 'Dune'})
        self.assertContains(response, 'Dune')
        self.assertNotContains(response, '1984')

    def test_search_by_author(self):
        response = self.client.get('/books', {'q': 'Orwell'})
        self.assertContains(response, '1984')


class BookAPITests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='apiuser', password='apipass123')
        Profile.objects.create(user=self.user, id_user=self.user.id)
        self.client = APIClient()
        Book.objects.create(bookTitle="Test Book", bookAuthors="Test Author", bookDesc="Desc")

    def test_get_books_requires_auth(self):
        response = self.client.get('/api/books/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_books_with_token(self):
        token_response = self.client.post('/api/token/', {
            'username': 'apiuser',
            'password': 'apipass123',
        })
        access_token = token_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')

        response = self.client.get('/api/books/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)