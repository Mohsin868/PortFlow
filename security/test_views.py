
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from freight.models import FreightManifest, Container
from security.models import SecurityHold, SecurityInspection

User = get_user_model()


class SecurityViewTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_superuser(
            username="securityadmin",
            email="securityadmin@example.com",
            password="TestPassword123!",
        )
        self.client.force_login(self.admin)

        self.manifest = FreightManifest.objects.create(
            manifest_number="SEC-TEST-001",
            carrier_name="Test Carrier",
            origin="Karachi",
            destination="Lahore",
            status=FreightManifest.Status.PROCESSING,
            created_by=self.admin,
        )

        self.container = Container.objects.create(
            manifest=self.manifest,
            container_number="SEC1234567",
            seal_number="SEAL-SEC-001",
            size_type="40ft",
            container_type="general",
            cargo_description="Test cargo",
            gross_weight_tons=20,
            declared_value=100000,
            origin_country="Pakistan",
            destination="Lahore",
            status=Container.Status.IN_YARD,
        )

    def test_dashboard_loads(self):
        response = self.client.get(reverse("security:dashboard"))
        self.assertEqual(response.status_code, 200)

    def test_inspection_form_loads(self):
        response = self.client.get(
            reverse("security:inspection_create")
        )
        self.assertEqual(response.status_code, 200)

    def test_hold_form_loads(self):
        response = self.client.get(
            reverse("security:hold_create")
        )
        self.assertEqual(response.status_code, 200)

    def test_inspection_creation(self):
        response = self.client.post(
            reverse("security:inspection_create"),
            {
                "container": self.container.pk,
                "inspection_type": "physical",
                "outcome": "passed",
                "findings": "No security discrepancies found.",
            },
        )

        self.assertEqual(SecurityInspection.objects.count(), 1)
        self.assertRedirects(
            response,
            reverse("security:dashboard"),
        )

    def test_hold_creation(self):
        response = self.client.post(
            reverse("security:hold_create"),
            {
                "container": self.container.pk,
                "reason": "Additional security verification required.",
            },
        )

        self.assertEqual(SecurityHold.objects.count(), 1)
        self.assertRedirects(
            response,
            reverse("security:dashboard"),
        )

    def test_hold_release(self):
        hold = SecurityHold.objects.create(
            container=self.container,
            reason="Security verification required.",
            imposed_by=self.admin,
        )

        response = self.client.post(
            reverse("security:hold_release", args=[hold.pk]),
            {
                "resolution_notes": "Verification completed successfully.",
            },
        )

        hold.refresh_from_db()
        self.assertEqual(hold.status, SecurityHold.Status.RELEASED)
        self.assertRedirects(
            response,
            reverse("security:dashboard"),
        )

    def test_hold_release_rejects_get(self):
        hold = SecurityHold.objects.create(
            container=self.container,
            reason="Security verification required.",
            imposed_by=self.admin,
        )

        response = self.client.get(
            reverse("security:hold_release", args=[hold.pk])
        )

        self.assertRedirects(
            response,
            reverse("security:dashboard"),
        )
        hold.refresh_from_db()
        self.assertEqual(hold.status, SecurityHold.Status.ACTIVE)

    def test_anonymous_user_cannot_access_dashboard(self):
        self.client.logout()

        response = self.client.get(reverse("security:dashboard"))

        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)
        self.assertIn("next=", response.url)
