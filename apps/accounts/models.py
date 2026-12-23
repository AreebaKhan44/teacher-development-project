import uuid
from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.db.models import Q

class Role(models.TextChoices):
    SUPER_ADMIN = "super_admin", "Super Admin"
    INSTITUTION_ADMIN = "institution_admin", "Institution Admin"
    PRINCIPAL = "principal", "Principal"
    HOD = "hod", "HOD / Academic Supervisor"
    TRAINER = "trainer", "Professional Trainer"
    TEACHER = "teacher", "Teacher"

class Manager(UserManager):
    def create_superuser(self, username, email=None, password=None, **extra):
        extra["role"] = Role.SUPER_ADMIN
        return super().create_superuser(username, email, password, **extra)

class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=30, choices=Role.choices, default=Role.TEACHER)
    institution = models.ForeignKey("institutions.Institution", models.PROTECT, null=True, blank=True)
    campus = models.ForeignKey("institutions.Campus", models.PROTECT, null=True, blank=True)
    department = models.ForeignKey("institutions.Department", models.PROTECT, null=True, blank=True)
    objects = Manager()
    class Meta:
        ordering = ["username"]
        constraints = [models.CheckConstraint(
            condition=Q(role="super_admin", institution__isnull=True)
            | (~Q(role="super_admin") & Q(institution__isnull=False)),
            name="user_tenant_matches_role")]
