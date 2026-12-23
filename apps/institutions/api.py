from rest_framework import serializers, viewsets
from apps.accounts.permissions import RolePermission, scope
from .models import Campus, Department, Institution

class TenantSerializer(serializers.ModelSerializer):
    """Forces the tenant for non-super-admins and rejects cross-tenant links."""
    def validate(self, attrs):
        user = self.context["request"].user
        current = getattr(self.instance, "institution", None)
        if user.role != "super_admin":
            attrs["institution"] = user.institution
        tenant = attrs.get("institution", current)
        if current and tenant != current:
            raise serializers.ValidationError({"institution": "Cannot be changed."})
        for name in ("campus", "department"):
            obj = attrs.get(name, getattr(self.instance, name, None))
            if obj and obj.institution != tenant:
                raise serializers.ValidationError({name: "Not part of this institution."})
        return attrs

class InstitutionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Institution
        fields = ["id", "name", "code", "is_active"]

class CampusSerializer(TenantSerializer):
    class Meta:
        model = Campus
        fields = ["id", "institution", "name", "code", "is_active"]
        extra_kwargs = {"institution": {"required": False}}
        validators = []
    def validate(self, attrs):
        attrs = super().validate(attrs)
        tenant = attrs.get("institution", getattr(self.instance, "institution", None))
        if not tenant:
            raise serializers.ValidationError({"institution": "Required."})
        code = attrs.get("code", getattr(self.instance, "code", None))
        clash = Campus.objects.filter(institution=tenant, code=code)
        if self.instance:
            clash = clash.exclude(pk=self.instance.pk)
        if clash.exists():
            raise serializers.ValidationError({"code": "Already used."})
        return attrs

class DepartmentSerializer(TenantSerializer):
    class Meta:
        model = Department
        fields = ["id", "institution", "campus", "name", "is_active"]
        extra_kwargs = {"institution": {"required": False}}
        validators = []
    def validate(self, attrs):
        campus = attrs.get("campus", getattr(self.instance, "campus", None))
        if self.context["request"].user.role == "super_admin" and not self.instance:
            attrs["institution"] = campus.institution
        attrs = super().validate(attrs)
        name = attrs.get("name", getattr(self.instance, "name", None))
        clash = Department.objects.filter(campus=campus, name=name)
        if self.instance:
            clash = clash.exclude(pk=self.instance.pk)
        if clash.exists():
            raise serializers.ValidationError({"name": "Already used."})
        return attrs

class SoftDeleteViewSet(viewsets.ModelViewSet):
    permission_classes = [RolePermission]
    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=["is_active", "updated_at"])

class InstitutionViewSet(SoftDeleteViewSet):
    resource = "institution"
    serializer_class = InstitutionSerializer
    def get_queryset(self):
        return scope(Institution.objects.order_by("name", "id"), self.request.user, "id")

class CampusViewSet(SoftDeleteViewSet):
    resource = "campus"
    serializer_class = CampusSerializer
    def get_queryset(self):
        return scope(Campus.objects.all(), self.request.user)

class DepartmentViewSet(SoftDeleteViewSet):
    resource = "department"
    serializer_class = DepartmentSerializer
    def get_queryset(self):
        return scope(Department.objects.all(), self.request.user)
