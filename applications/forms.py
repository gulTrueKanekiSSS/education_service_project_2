from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Application, Review, User


class BootstrapMixin:
    def apply_bootstrap(self):
        for field in self.fields.values():
            css = field.widget.attrs.get('class', '')
            widget_name = field.widget.__class__.__name__.lower()
            bootstrap_class = 'form-select' if 'select' in widget_name else 'form-control'
            field.widget.attrs['class'] = (css + ' ' + bootstrap_class).strip()
            field.widget.attrs.setdefault('placeholder', field.label or '')


class RegistrationForm(BootstrapMixin, UserCreationForm):
    username = forms.CharField(label='Логин')
    full_name = forms.CharField(label='ФИО')
    phone = forms.CharField(label='Телефон')
    email = forms.EmailField(label='Адрес электронной почты')
    password1 = forms.CharField(label='Пароль', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Повторите пароль', widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ('username', 'password1', 'password2', 'full_name', 'phone', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()
        self.fields['username'].help_text = 'Только латиница и цифры, не менее 6 символов.'
        self.fields['password1'].help_text = 'Минимум 8 символов.'
        self.fields['password2'].help_text = ''
        self.fields['phone'].widget.attrs['placeholder'] = '8(999)123-45-67'

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError('Пользователь с таким логином уже существует.')
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('Пользователь с таким email уже существует.')
        return email


class LoginForm(BootstrapMixin, forms.Form):
    username = forms.CharField(label='Логин')
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request
        self.user = None
        self.apply_bootstrap()

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')
        if username and password:
            self.user = authenticate(self.request, username=username, password=password)
            if self.user is None:
                raise ValidationError('Неверный логин или пароль.')
        return cleaned_data

    def get_user(self):
        return self.user


class ApplicationForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Application
        fields = ('course_name', 'start_date', 'payment_method')
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()

    def clean_start_date(self):
        start_date = self.cleaned_data['start_date']
        if start_date < timezone.localdate():
            raise ValidationError('Дата начала обучения не может быть раньше текущей даты.')
        return start_date


class ReviewForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Review
        fields = ('text',)
        widgets = {
            'text': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Оставьте отзыв о качестве образовательных услуг'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class AdminApplicationStatusForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ('status',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].widget.attrs['class'] = 'form-select form-select-sm'
        self.fields['status'].choices = [
            (Application.STATUS_IN_PROGRESS, 'Идет обучение'),
            (Application.STATUS_COMPLETED, 'Обучение завершено'),
        ]
