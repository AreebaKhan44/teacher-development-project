import uuid
from django.db import models

class BaseModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True

class Institution(BaseModel):
    name = models.CharField(max_length=200)
    code = models.SlugField(unique=True)
    def __str__(self):
        return self.name

class Campus(BaseModel):
    institution = models.ForeignKey(Institution, models.PROTECT, related_name="campuses")
    name = models.CharField(max_length=200)
    code = models.SlugField()
    class Meta:
        ordering = ["name", "id"]
        constraints = [models.UniqueConstraint(fields=["institution", "code"], name="uniq_campus_code")]
    def __str__(self):
        return self.name

class Department(BaseModel):
    institution = models.ForeignKey(Institution, models.PROTECT, related_name="departments")
    campus = models.ForeignKey(Campus, models.PROTECT, related_name="departments")
    name = models.CharField(max_length=200)
    class Meta:
        ordering = ["name", "id"]
        constraints = [models.UniqueConstraint(fields=["campus", "name"], name="uniq_department_name")]
    def __str__(self):
        return self.name
