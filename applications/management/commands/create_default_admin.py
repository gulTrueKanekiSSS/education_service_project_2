from django.core.management.base import BaseCommand
from applications.models import User


class Command(BaseCommand):
    help = 'Создает администратора проекта с логином Admin и паролем KorokNET.'

    def handle(self, *args, **options):
        username = 'Admin'
        password = 'KorokNET'
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'full_name': 'Администратор системы',
                'phone': '8(000)000-00-00',
                'email': 'admin@example.com',
                'role': User.ROLE_ADMIN,
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(self.style.SUCCESS('Администратор Admin создан. Пароль: KorokNET'))
        else:
            changed = False
            if not user.is_project_admin():
                user.role = User.ROLE_ADMIN
                user.is_staff = True
                user.is_superuser = True
                changed = True
            user.set_password(password)
            user.save()
            self.stdout.write(self.style.WARNING('Администратор Admin уже существовал. Пароль обновлен на KorokNET.'))
