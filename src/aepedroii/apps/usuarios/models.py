from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UsuarioManager(BaseUserManager):
    """Manager customizado para o modelo Usuario."""

    def create_user(self, email, password=None, is_active=True, is_staff=False, is_superuser=False):
        if not email:
            raise ValueError("O e-mail deve ser fornecido")
        email = self.normalize_email(email)
        user = self.model(email=email)
        user.is_active = is_active
        user.is_staff = is_staff
        user.is_superuser = is_superuser

        if password:
            user.set_password(password)

        user.save(using=self._db)
        return user

    def create_superuser(self, email, password):
        if not str(password).strip():
            raise ValueError("A senha deve ser fornecida")
        return self.create_user(
            email=email,
            password=password,
            is_active=True,
            is_staff=True,
            is_superuser=True,
        )


class Usuario(AbstractBaseUser, PermissionsMixin):
    """Modelo para armazenar usuários."""

    email = models.EmailField(
        verbose_name="E-mail do usuário",
        max_length=194,
        unique=True,
    )
    is_active = models.BooleanField(
        verbose_name="Usuário está ativo",
        default=True,
    )
    is_staff = models.BooleanField(
        verbose_name="Usuário é da equipe",
        default=False,
    )
    is_superuser = models.BooleanField(
        verbose_name="Usuário é um superusuário",
        default=False,
    )

    USERNAME_FIELD = "email"

    # Manager customizado
    objects = UsuarioManager()

    class Meta:
        verbose_name = "Usuário"
        verbose_name_plural = "Usuários"
        db_table = "usuarios"

    def __str__(self):
        return self.email
