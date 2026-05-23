from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse


class User(AbstractUser):
    ROLE_USER = 'user'
    ROLE_ADMIN = 'admin'
    ROLE_CHOICES = [
        (ROLE_USER, 'Пользователь'),
        (ROLE_ADMIN, 'Администратор'),
    ]

    username_validator = RegexValidator(
        regex=r'^[A-Za-z0-9]{6,}$',
        message='Логин должен содержать только латинские буквы и цифры, не менее 6 символов.',
    )
    full_name_validator = RegexValidator(
        regex=r'^[А-Яа-яЁё\s]+$',
        message='ФИО должно содержать только символы кириллицы и пробелы.',
    )
    phone_validator = RegexValidator(
        regex=r'^8\(\d{3}\)\d{3}-\d{2}-\d{2}$',
        message='Телефон должен быть в формате 8(XXX)XXX-XX-XX.',
    )

    username = models.CharField(
        'Логин',
        max_length=150,
        unique=True,
        validators=[username_validator],
        help_text='Латиница и цифры, не менее 6 символов.',
    )
    full_name = models.CharField('ФИО', max_length=255, validators=[full_name_validator])
    phone = models.CharField('Телефон', max_length=16, validators=[phone_validator])
    email = models.EmailField('Email', unique=True)
    role = models.CharField('Роль', max_length=20, choices=ROLE_CHOICES, default=ROLE_USER)

    def is_project_admin(self):
        return self.role == self.ROLE_ADMIN or self.is_staff or self.is_superuser

    def __str__(self):
        return f'{self.username} — {self.full_name}'


class Application(models.Model):
    STATUS_NEW = 'new'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_COMPLETED = 'completed'
    STATUS_CHOICES = [
        (STATUS_NEW, 'Новая'),
        (STATUS_IN_PROGRESS, 'Идет обучение'),
        (STATUS_COMPLETED, 'Обучение завершено'),
    ]

    PAYMENT_CASH = 'cash'
    PAYMENT_TRANSFER = 'transfer'
    PAYMENT_CHOICES = [
        (PAYMENT_CASH, 'Наличными'),
        (PAYMENT_TRANSFER, 'Переводом по номеру телефона'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications', verbose_name='Пользователь')
    course_name = models.CharField('Наименование курса', max_length=255)
    start_date = models.DateField('Желаемая дата начала обучения')
    payment_method = models.CharField('Способ оплаты', max_length=20, choices=PAYMENT_CHOICES)
    status = models.CharField('Статус заявки', max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'

    def __str__(self):
        return f'{self.course_name} — {self.user.username}'

    def get_absolute_url(self):
        return reverse('applications:list')


class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews', verbose_name='Пользователь')
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='review', verbose_name='Заявка')
    text = models.TextField('Отзыв')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'

    def __str__(self):
        return f'Отзыв от {self.user.username} по заявке #{self.application_id}'
