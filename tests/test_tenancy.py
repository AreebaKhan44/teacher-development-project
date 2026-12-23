from rest_framework.test import APITestCase
from apps.accounts.models import User
from apps.institutions.models import Campus, Institution

class TenancyTests(APITestCase):
    def setUp(self):
        self.a = Institution.objects.create(name="A", code="a")
        self.b = Institution.objects.create(name="B", code="b")
        self.cb = Campus.objects.create(institution=self.b, name="B Main", code="main")
        self.admin = self.make("admin_a", "institution_admin")
        self.teacher = self.make("teacher_a", "teacher")

    def make(self, name, role):
        return User.objects.create_user(name, f"{name}@x.test", "Str0ng!Passw0rd",
                                        role=role, institution=self.a)

    def test_anonymous_blocked(self):
        self.assertEqual(self.client.get("/api/v1/campuses/").status_code, 403)

    def test_other_tenant_hidden(self):
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.get(f"/api/v1/campuses/{self.cb.pk}/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/v1/campuses/{self.cb.pk}/").status_code, 404)

    def test_tenant_is_forced(self):
        self.client.force_authenticate(self.admin)
        r = self.client.post("/api/v1/campuses/", {"name": "N", "code": "n", "institution": self.b.pk})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Campus.objects.get(code="n").institution, self.a)

    def test_cross_tenant_link_rejected(self):
        self.client.force_authenticate(self.admin)
        r = self.client.post("/api/v1/departments/", {"name": "Math", "campus": self.cb.pk})
        self.assertEqual(r.status_code, 400)

    def test_teacher_limits(self):
        self.client.force_authenticate(self.teacher)
        self.assertEqual(self.client.post("/api/v1/campuses/", {}).status_code, 403)
        self.assertEqual(self.client.get("/api/v1/accounts/").data["count"], 1)

    def test_no_role_escalation(self):
        self.client.force_authenticate(self.admin)
        r = self.client.patch(f"/api/v1/accounts/{self.teacher.pk}/", {"role": "super_admin"})
        self.assertEqual(r.status_code, 400)
