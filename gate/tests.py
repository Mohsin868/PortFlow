
from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from accounts.models import User
from freight.models import Container, FreightManifest

from .models import GatePass, GateRelease
from .services import issue_gate_pass, release_container


class GateServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="gate_test_user",
            password="test-password-123",
            role=User.Role.SECURITY_OFFICER,
        )

        self.manifest = FreightManifest.objects.create(
            manifest_number="TEST-GATE-001",
            carrier_name="Test Carrier",
            origin="Karachi",
            destination="Lahore",
            status=FreightManifest.Status.PROCESSING,
            created_by=self.user,
        )

        self.container = Container.objects.create(
            manifest=self.manifest,
            container_number="TESTGATE0001",
            cargo_description="Test cargo",
            gross_weight_tons=Decimal("10.000"),
            declared_value=Decimal("100000.00"),
            origin_country="Pakistan",
            destination="Lahore",
            status=Container.Status.IN_YARD,
        )

    def create_gate_pass(self, valid_until=None):
        return GatePass.objects.create(
            container=self.container,
            pass_number="PF-GATE-TEST001",
            issued_by=self.user,
            valid_until=(
                valid_until
                or timezone.now() + timedelta(hours=24)
            ),
        )

    @patch("gate.services.check_container_clearance", return_value=[])
    def test_issue_gate_pass_successfully(self, mock_clearance):
        gate_pass = issue_gate_pass(
            self.container.pk,
            self.user,
        )

        self.assertEqual(gate_pass.container, self.container)
        self.assertEqual(gate_pass.issued_by, self.user)
        self.assertEqual(gate_pass.status, GatePass.Status.ISSUED)
        self.assertTrue(gate_pass.pass_number.startswith("PF-GATE-"))
        mock_clearance.assert_called_once()

    @patch(
        "gate.services.check_container_clearance",
        return_value=["Customs declaration is not approved."],
    )
    def test_issue_rejected_when_clearance_is_blocked(self, mock_clearance):
        with self.assertRaises(ValidationError):
            issue_gate_pass(self.container.pk, self.user)

        self.assertEqual(GatePass.objects.count(), 0)

    @patch("gate.services.check_container_clearance", return_value=[])
    def test_duplicate_gate_pass_is_rejected(self, mock_clearance):
        self.create_gate_pass()

        with self.assertRaises(ValidationError):
            issue_gate_pass(self.container.pk, self.user)

        self.assertEqual(GatePass.objects.count(), 1)

    @patch("gate.services.check_container_clearance", return_value=[])
    def test_release_container_successfully(self, mock_clearance):
        gate_pass = self.create_gate_pass()

        release = release_container(
            gate_pass_id=gate_pass.pk,
            user=self.user,
            vehicle_registration="LEB-2026",
            driver_name="Test Driver",
            release_notes="Automated test release.",
        )

        gate_pass.refresh_from_db()
        self.container.refresh_from_db()

        self.assertEqual(release.gate_pass, gate_pass)
        self.assertEqual(release.container, self.container)
        self.assertEqual(release.status, GateRelease.Status.RELEASED)
        self.assertEqual(gate_pass.status, GatePass.Status.USED)
        self.assertEqual(
            self.container.status,
            Container.Status.DEPARTED,
        )
        mock_clearance.assert_called_once()

    @patch("gate.services.check_container_clearance", return_value=[])
    def test_expired_gate_pass_cannot_release_container(self, mock_clearance):
        gate_pass = self.create_gate_pass(
            valid_until=timezone.now() - timedelta(hours=1)
        )

        with self.assertRaisesMessage(
            ValidationError,
            "Gate pass has expired.",
        ):
            release_container(
                gate_pass.pk,
                self.user,
                "LEB-2026",
                "Test Driver",
            )

        self.container.refresh_from_db()
        self.assertEqual(self.container.status, Container.Status.IN_YARD)
        self.assertEqual(GateRelease.objects.count(), 0)
        mock_clearance.assert_not_called()

    @patch(
        "gate.services.check_container_clearance",
        return_value=["An active Security hold exists."],
    )
    def test_active_hold_blocks_container_release(self, mock_clearance):
        gate_pass = self.create_gate_pass()

        with self.assertRaises(ValidationError):
            release_container(
                gate_pass.pk,
                self.user,
                "LEB-2026",
                "Test Driver",
            )

        gate_pass.refresh_from_db()
        self.container.refresh_from_db()

        self.assertEqual(gate_pass.status, GatePass.Status.ISSUED)
        self.assertEqual(self.container.status, Container.Status.IN_YARD)
        self.assertEqual(GateRelease.objects.count(), 0)

    @patch("gate.services.check_container_clearance", return_value=[])
    def test_used_gate_pass_cannot_be_used_again(self, mock_clearance):
        gate_pass = self.create_gate_pass()
        gate_pass.status = GatePass.Status.USED
        gate_pass.save(update_fields=["status"])

        with self.assertRaisesMessage(
            ValidationError,
            "Gate pass is not active.",
        ):
            release_container(
                gate_pass.pk,
                self.user,
                "LEB-2026",
                "Test Driver",
            )

        self.assertEqual(GateRelease.objects.count(), 0)
        mock_clearance.assert_not_called()
