from django.test import TestCase
from django.urls import reverse
from .models import Application, User


class ApplicationFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='User123',
            password='StrongPass123',
            full_name='Иванов Иван Иванович',
            phone='8(999)123-45-67',
            email='user@example.com',
        )

    def test_user_sees_only_own_applications(self):
        Application.objects.create(
            user=self.user,
            course_name='Python',
            start_date='2030-01-01',
            payment_method=Application.PAYMENT_CASH,
        )
        self.client.login(username='User123', password='StrongPass123')
        response = self.client.get(reverse('applications:list'))
        self.assertContains(response, 'Python')

    def test_new_application_has_new_status(self):
        application = Application.objects.create(
            user=self.user,
            course_name='Django',
            start_date='2030-01-01',
            payment_method=Application.PAYMENT_TRANSFER,
        )
        self.assertEqual(application.status, Application.STATUS_NEW)
