
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from freight.models import Container, FreightManifest, Wagon
from freight.services import (
    record_manifest_arrival,
    start_manifest_processing,
    submit_manifest,
)


User = get_user_model()


class FreightWorkflowTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="freight_operator",
            password="test-password-123",
            role=User.Role.FREIGHT_OPERATOR,
        )

        self.manifest = FreightManifest.objects.create(
            manifest_number="PF-TEST-001",
            carrier_name="PortFlow Rail Logistics",
            origin="Karachi",
            destination="Lahore",
            created_by=self.user,
        )

    def create_wagon(self):
        return Wagon.objects.create(
            manifest=self.manifest,
            wagon_number="PF-WGN-TEST-001",
            wagon_type="Flatbed",
            sequence_number=1,
            payload_capacity_tons=Decimal("60.00"),
        )

    def create_container(self, wagon=None):
        return Container.objects.create(
            manifest=self.manifest,
            wagon=wagon,
            container_number="TCLU1234567",
            cargo_description="General merchandise",
            gross_weight_tons=Decimal("12.500"),
            declared_value=Decimal("500000.00"),
            origin_country="Pakistan",
            destination="Lahore",
        )

    def test_manifest_cannot_be_submitted_without_containers(self):
        with self.assertRaises(ValidationError):
            submit_manifest(self.manifest.id)

        self.manifest.refresh_from_db()

        self.assertEqual(
            self.manifest.status,
            FreightManifest.Status.DRAFT,
        )

    def test_draft_manifest_can_be_submitted(self):
        self.create_container()

        result = submit_manifest(self.manifest.id)

        self.assertEqual(
            result.status,
            FreightManifest.Status.SUBMITTED,
        )
        self.assertIsNotNone(result.submitted_at)

    def test_submitted_manifest_can_arrive(self):
        wagon = self.create_wagon()
        container = self.create_container(wagon=wagon)

        submit_manifest(self.manifest.id)

        result = record_manifest_arrival(self.manifest.id)

        wagon.refresh_from_db()
        container.refresh_from_db()

        self.assertEqual(
            result.status,
            FreightManifest.Status.ARRIVED,
        )
        self.assertIsNotNone(result.actual_arrival)

        self.assertEqual(
            wagon.status,
            Wagon.Status.ARRIVED,
        )

        self.assertEqual(
            container.status,
            Container.Status.ARRIVED,
        )

    def test_arrived_manifest_can_start_processing(self):
        self.create_container()
        submit_manifest(self.manifest.id)
        record_manifest_arrival(self.manifest.id)

        result = start_manifest_processing(self.manifest.id)

        self.assertEqual(
            result.status,
            FreightManifest.Status.PROCESSING,
        )

    def test_submitted_manifest_cannot_be_submitted_again(self):
        self.create_container()
        submit_manifest(self.manifest.id)

        with self.assertRaises(ValidationError):
            submit_manifest(self.manifest.id)

    def test_draft_manifest_cannot_be_marked_as_arrived(self):
        with self.assertRaises(ValidationError):
            record_manifest_arrival(self.manifest.id)

    def test_draft_manifest_cannot_start_processing(self):
        with self.assertRaises(ValidationError):
            start_manifest_processing(self.manifest.id)
