"""Single source of truth for RBAC and tenant scoping."""
from rest_framework.permissions import BasePermission
from .models import Role

ALL = {"view", "add", "change", "delete"}
VIEW = {"view"}
SA, IA, PR, HOD, TR, TE = Role.values
MATRIX = {
    "institution": {SA: ALL, IA: VIEW, PR: VIEW, HOD: VIEW, TR: VIEW, TE: VIEW},
    "campus":      {SA: ALL, IA: ALL, PR: VIEW, HOD: VIEW, TR: VIEW, TE: VIEW},
    "department":  {SA: ALL, IA: ALL, PR: VIEW, HOD: VIEW, TR: VIEW, TE: VIEW},
    "user":        {SA: ALL, IA: ALL, PR: VIEW, HOD: VIEW, TR: VIEW, TE: VIEW},
}
ACTIONS = {"list": "view", "retrieve": "view", "create": "add",
           "update": "change", "partial_update": "change", "destroy": "delete"}

class RolePermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user.is_authenticated:
            return False
        if user.role != SA and not (user.institution and user.institution.is_active):
            return False
        return ACTIONS.get(view.action) in MATRIX[view.resource].get(user.role, set())

def scope(queryset, user, field="institution_id"):
    """Restrict a queryset to the user's tenant."""
    if user.role == SA:
        return queryset
    if not user.institution_id:
        return queryset.none()
    return queryset.filter(**{field: user.institution_id})
