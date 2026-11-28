from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, school_email, password=None, **extra_fields):
        if not school_email:
            raise ValueError("A school email is required.")
        school_email = self.normalize_email(school_email).lower()
        user = self.model(school_email=school_email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, school_email, password=None, **extra_fields):
        extra_fields.setdefault("role", "Administrator")
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(school_email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    class Role(models.TextChoices):
        STUDENT = "Student", "Student"
        ADMINISTRATOR = "Administrator", "Administrator"

    class Status(models.TextChoices):
        ACTIVE = "Active", "Active"
        SUSPENDED = "Suspended", "Suspended"

    user_id = models.AutoField(primary_key=True)
    school_email = models.EmailField("school email", max_length=100, unique=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    role = models.CharField(max_length=15, choices=Role.choices, default=Role.STUDENT)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.ACTIVE)
    trust_score = models.DecimalField(
        max_digits=3, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Average of ratings received. Empty means Unrated.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    # AbstractBaseUser.password stores the hash (the SDD's password_hash).

    USERNAME_FIELD = "school_email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    objects = UserManager()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(trust_score__isnull=True)
                | Q(trust_score__gte=1, trust_score__lte=5),
                name="user_trust_score_1_to_5",
            ),
        ]

    # BR-05: suspended users cannot log in (Django checks is_active at login).
    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE

    # Lets Administrators use /admin/
    @property
    def is_staff(self):
        return self.role == self.Role.ADMINISTRATOR

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMINISTRATOR

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def get_short_name(self):
        return self.first_name

    def __str__(self):
        return self.school_email