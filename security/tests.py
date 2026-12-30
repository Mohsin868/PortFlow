
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from freight.models import Container, FreightManifest

from .models import SecurityHold, SecurityInspection
from .services import (
    record_security_inspection,
    place_security_hold,
    release_security_hold,
)


User = get_user_model()


class SecurityServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="security_test",
            password="test-password-123",
        )

        self.manifest = FreightManifest.objects.create(
            manifest_number="TEST-SEC-001",
            carrier_name="Test Security Carrier",
            origin="Karachi",
            destination="Lahore",
            created_by=self.user,
            status=FreightManifest.Status.PROCESSING,
        )

        self.container = Container.objects.create(
            manifest=self.manifest,
            container_number="TESTSEC12345",
            seal_number="SEAL-SEC-001",
            size_type="40ft",
            container_type="general",
            cargo_description="Security test cargo",
            gross_weight_tons="20.500",
            declared_value="500000.00",
            origin_country="Pakistan",
            destination="Lahore",
            status=Container.Status.IN_YARD,
        )

    def test_record_passed_security_inspection(self):
        inspection = record_security_inspection(
            self.container.pk,
            SecurityInspection.InspectionType.SEAL,
            SecurityInspection.Outcome.PASSED,
            self.user,
            "Container seal verified successfully.",
        )

        self.assertEqual(
            inspection.outcome,
            SecurityInspection.Outcome.PASSED,
        )
        self.assertIsNotNone(inspection.inspected_at)

    def test_record_pending_inspection(self):
        inspection = record_security_inspection(
            self.container.pk,
            SecurityInspection.InspectionType.DOCUMENT,
            SecurityInspection.Outcome.PENDING,
            self.user,
        )

        self.assertIsNone(inspection.inspected_at)

    def test_reject_flagged_inspection_without_findings(self):
        with self.assertRaises(ValidationError):
            record_security_inspection(
                self.container.pk,
                SecurityInspection.InspectionType.PHYSICAL,
                SecurityInspection.Outcome.FLAGGED,
                self.user,
            )

    def test_reject_failed_inspection_without_findings(self):
        with self.assertRaises(ValidationError):
            record_security_inspection(
                self.container.pk,
                SecurityInspection.InspectionType.PHYSICAL,
                SecurityInspection.Outcome.FAILED,
                self.user,
            )

    def test_reject_inspection_for_non_processing_manifest(self):
        self.manifest.status = FreightManifest.Status.SUBMITTED
        self.manifest.save()

        with self.assertRaises(ValidationError):
            record_security_inspection(
                self.container.pk,
                SecurityInspection.InspectionType.SEAL,
                SecurityInspection.Outcome.PASSED,
                self.user,
            )

    def test_reject_inspection_for_container_not_in_yard(self):
        self.container.status = Container.Status.REGISTERED
        self.container.save()

        with self.assertRaises(ValidationError):
            record_security_inspection(
                self.container.pk,
                SecurityInspection.InspectionType.SEAL,
                SecurityInspection.Outcome.PASSED,
                self.user,
            )

    def test_place_security_hold(self):
        hold = place_security_hold(
            self.container.pk,
            "Seal discrepancy requires investigation.",
            self.user,
        )

        self.assertEqual(hold.status, SecurityHold.Status.ACTIVE)

    def test_reject_security_hold_with_short_reason(self):
        with self.assertRaises(ValidationError):
            place_security_hold(
                self.container.pk,
                "Bad",
                self.user,
            )

    def test_reject_security_hold_for_departed_container(self):
        self.container.status = Container.Status.DEPARTED
        self.container.save()

        with self.assertRaises(ValidationError):
            place_security_hold(
                self.container.pk,
                "Security investigation required.",
                self.user,
            )

    def test_release_security_hold(self):
        hold = place_security_hold(
            self.container.pk,
            "Security investigation required.",
            self.user,
        )

        released = release_security_hold(
            hold.pk,
            self.user,
            "Investigation completed successfully.",
        )

        self.assertEqual(released.status, SecurityHold.Status.RELEASED)
        self.assertEqual(released.resolved_by, self.user)
        self.assertIsNotNone(released.resolved_at)

    def test_reject_hold_release_without_resolution_notes(self):
        hold = place_security_hold(
            self.container.pk,
            "Security investigation required.",
            self.user,
        )

        with self.assertRaises(ValidationError):
            release_security_hold(
                hold.pk,
                self.user,
                "",
            )

    def test_reject_releasing_already_released_hold(self):
        hold = place_security_hold(
            self.container.pk,
            "Security investigation required.",
            self.user,
        )

        release_security_hold(
            hold.pk,
            self.user,
            "Investigation completed successfully.",
        )

        with self.assertRaises(ValidationError):
            release_security_hold(
                hold.pk,
                self.user,
                "Attempted second release.",
            )
