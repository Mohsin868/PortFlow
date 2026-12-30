
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from yard.models import Yard, YardZone, YardSlot


class YardDashboardTests(TestCase):

    def setUp(self):
        self.url = reverse("yard:dashboard")

        self.admin = User.objects.create_user(
            username="yard_admin",
            password="TestPassword123!",
            role=User.Role.ADMINISTRATOR,
        )

        self.operator = User.objects.create_user(
            username="yard_operator",
            password="TestPassword123!",
            role=User.Role.YARD_OPERATOR,
        )

        self.importer = User.objects.create_user(
            username="yard_importer",
            password="TestPassword123!",
            role=User.Role.IMPORTER,
        )

        self.yard = Yard.objects.create(
            name="Test Dry Port",
            code="TEST-01",
            location="Lahore",
        )

        self.zone = YardZone.objects.create(
            yard=self.yard,
            name="Import Zone",
            code="IMP-TEST",
            zone_type=YardZone.ZoneType.IMPORT,
        )

        YardSlot.objects.create(
            zone=self.zone,
            code="SLOT-01",
            status=YardSlot.Status.AVAILABLE,
        )

        YardSlot.objects.create(
            zone=self.zone,
            code="SLOT-02",
            status=YardSlot.Status.OCCUPIED,
        )

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_administrator_can_access_dashboard(self):
        self.client.force_login(self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "yard/dashboard.html")

    def test_yard_operator_can_access_dashboard(self):
        self.client.force_login(self.operator)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

    def test_importer_is_denied_access(self):
        self.client.force_login(self.importer)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 403)

    def test_dashboard_displays_correct_capacity(self):
        self.client.force_login(self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        yard_data = response.context["yard_data"]

        self.assertEqual(len(yard_data), 1)

        capacity = yard_data[0]["capacity"]

        self.assertEqual(capacity["total_slots"], 2)
        self.assertEqual(capacity["available_slots"], 1)
        self.assertEqual(capacity["occupied_slots"], 1)
        self.assertEqual(capacity["utilization_percentage"], 50.0)

    def test_inactive_yard_is_not_displayed(self):
        self.yard.is_active = False
        self.yard.save()

        self.client.force_login(self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["yard_data"]), 0)
