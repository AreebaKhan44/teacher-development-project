from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from apps.institutions.api import SoftDeleteViewSet, TenantSerializer
from .models import Role, User
from .permissions import scope

class UserSerializer(TenantSerializer):
    password = serializers.CharField(write_only=True, required=False)
    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "password",
                  "role", "institution", "campus", "department", "is_active"]

    def validate(self, attrs):
        actor = self.context["request"].user
        role = attrs.get("role", getattr(self.instance, "role", Role.TEACHER))
        if role == Role.SUPER_ADMIN:
            raise serializers.ValidationError({"role": "Use the createsuperuser command."})
        attrs = super().validate(attrs)
        if actor.role == Role.SUPER_ADMIN and not attrs.get(
                "institution", getattr(self.instance, "institution", None)):
            raise serializers.ValidationError({"institution": "Required."})
        campus = attrs.get("campus", getattr(self.instance, "campus", None))
        dept = attrs.get("department", getattr(self.instance, "department", None))
        if dept and dept.campus != campus:
            raise serializers.ValidationError({"department": "Not part of this campus."})
        if "password" in attrs:
            validate_password(attrs["password"])
        elif not self.instance:
            raise serializers.ValidationError({"password": "Required."})
        return attrs

    def save(self, **kwargs):
        password = self.validated_data.pop("password", None)
        user = super().save(**kwargs)
        if password:
            user.set_password(password)
            user.save(update_fields=["password"])
        return user

class UserViewSet(SoftDeleteViewSet):
    resource = "user"
    serializer_class = UserSerializer
    def get_queryset(self):
        user = self.request.user
        qs = scope(User.objects.all(), user)
        if user.role in (Role.SUPER_ADMIN, Role.INSTITUTION_ADMIN, Role.PRINCIPAL):
            return qs
        if user.role == Role.HOD and user.department_id:
            return qs.filter(department_id=user.department_id)
        return qs.filter(pk=user.pk)
