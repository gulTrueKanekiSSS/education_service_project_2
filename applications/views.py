from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    AdminApplicationStatusForm,
    ApplicationForm,
    LoginForm,
    RegistrationForm,
    ReviewForm,
)
from .models import Application, Review


def home(request):
    if request.user.is_authenticated:
        if request.user.is_project_admin():
            return redirect('applications:admin_panel')
        return redirect('applications:list')
    return redirect('applications:login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.role = user.ROLE_USER
        user.save()
        messages.success(request, 'Пользователь успешно создан. Теперь можно войти в систему.')
        return redirect('applications:login')
    return render(request, 'applications/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = LoginForm(request, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        messages.success(request, 'Вы успешно вошли в систему.')
        return redirect('home')
    return render(request, 'applications/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы.')
    return redirect('applications:login')


@login_required
def application_list(request):
    if request.user.is_project_admin():
        return redirect('applications:admin_panel')
    applications = Application.objects.filter(user=request.user).select_related('user').prefetch_related('review')
    return render(request, 'applications/application_list.html', {'applications': applications})


@login_required
def application_create(request):
    if request.user.is_project_admin():
        return redirect('applications:admin_panel')
    form = ApplicationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        application = form.save(commit=False)
        application.user = request.user
        application.status = Application.STATUS_NEW
        application.save()
        messages.success(request, 'Заявка отправлена на рассмотрение администратору.')
        return redirect('applications:list')
    return render(request, 'applications/application_form.html', {'form': form})


@login_required
def review_create(request, application_id):
    application = get_object_or_404(Application, id=application_id, user=request.user)
    if hasattr(application, 'review'):
        messages.warning(request, 'Отзыв для этой заявки уже оставлен.')
        return redirect('applications:list')
    form = ReviewForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        review = form.save(commit=False)
        review.user = request.user
        review.application = application
        review.save()
        messages.success(request, 'Отзыв успешно сохранён.')
        return redirect('applications:list')
    return render(request, 'applications/review_form.html', {'form': form, 'application': application})


def is_admin(user):
    return user.is_authenticated and user.is_project_admin()


@user_passes_test(is_admin, login_url='applications:login')
def admin_panel(request):
    applications = Application.objects.select_related('user').prefetch_related('review').all()
    return render(request, 'applications/admin_panel.html', {'applications': applications})


@user_passes_test(is_admin, login_url='applications:login')
def admin_application_update(request, application_id):
    application = get_object_or_404(Application, id=application_id)
    if request.method != 'POST':
        return redirect('applications:admin_panel')
    form = AdminApplicationStatusForm(request.POST, instance=application)
    if form.is_valid():
        form.save()
        messages.success(request, 'Статус заявки обновлён.')
    else:
        messages.error(request, 'Не удалось изменить статус заявки.')
    return redirect('applications:admin_panel')
