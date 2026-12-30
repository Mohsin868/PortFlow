
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from freight.models import Container, FreightManifest
from yard.models import Yard, YardSlot, YardZone
from yard.services import assign_container_to_slot


User = get_user_model()


class YardAssignmentTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="yard_test_user",
            password="test-password-123",
            role=User.Role.YARD_OPERATOR,
        )

        self.manifest = FreightManifest.objects.create(
            manifest_number="PF-YARD-TEST-001",
            carrier_name="PortFlow Rail Logistics",
            origin="Karachi",
            destination="Lahore",
            created_by=self.user,
            status=FreightManifest.Status.PROCESSING,
        )

        self.container = Container.objects.create(
            manifest=self.manifest,
            container_number="YARD1234567",
            cargo_description="General merchandise",
            gross_weight_tons=Decimal("12.500"),
            declared_value=Decimal("500000.00"),
            origin_country="Pakistan",
            destination="Lahore",
            status=Container.Status.ARRIVED,
        )

        self.yard = Yard.objects.create(
            name="Test Dry Port",
            code="TEST-YARD",
            location="Lahore",
        )

        self.zone = YardZone.objects.create(
            yard=self.yard,
            name="General Storage",
            code="TEST-ZONE",
        )

        self.slot = YardSlot.objects.create(
            zone=self.zone,
            code="TEST-SLOT-001",
            capacity=1,
        )

    def test_arrived_container_can_be_assigned_to_available_slot(self):
        result = assign_container_to_slot(
            self.container.id,
            self.slot.id,
        )

        self.container.refresh_from_db()
        self.slot.refresh_from_db()

        self.assertEqual(
            result.yard_slot_id,
            self.slot.id,
        )

        self.assertEqual(
            self.container.status,
            Container.Status.IN_YARD,
        )

        self.assertEqual(
            self.slot.status,
            YardSlot.Status.OCCUPIED,
        )

    def test_container_from_non_processing_manifest_cannot_be_assigned(self):
        self.manifest.status = FreightManifest.Status.ARRIVED
        self.manifest.save(update_fields=["status"])

        with self.assertRaises(ValidationError):
            assign_container_to_slot(
                self.container.id,
                self.slot.id,
            )

        self.container.refresh_from_db()
        self.slot.refresh_from_db()

        self.assertIsNone(self.container.yard_slot_id)
        self.assertEqual(
            self.slot.status,
            YardSlot.Status.AVAILABLE,
        )

    def test_container_not_in_arrived_status_cannot_be_assigned(self):
        self.container.status = Container.Status.REGISTERED
        self.container.save(update_fields=["status"])

        with self.assertRaises(ValidationError):
            assign_container_to_slot(
                self.container.id,
                self.slot.id,
            )

    def test_unavailable_slot_cannot_be_assigned(self):
        self.slot.status = YardSlot.Status.BLOCKED
        self.slot.save(update_fields=["status"])

        with self.assertRaises(ValidationError):
            assign_container_to_slot(
                self.container.id,
                self.slot.id,
            )

        self.container.refresh_from_db()

        self.assertIsNone(self.container.yard_slot_id)

    def test_container_cannot_be_assigned_twice(self):
        assign_container_to_slot(
            self.container.id,
            self.slot.id,
        )

        with self.assertRaises(ValidationError):
            assign_container_to_slot(
                self.container.id,
                self.slot.id,
            )

    def test_inactive_yard_slot_cannot_be_assigned(self):
        self.slot.is_active = False
        self.slot.save(update_fields=["is_active"])

        with self.assertRaises(ValidationError):
            assign_container_to_slot(
                self.container.id,
                self.slot.id,
            )

    
    def test_slot_accepts_containers_up_to_capacity(self):
        self.slot.capacity = 2
        self.slot.save(update_fields=["capacity"])

        second_container = Container.objects.create(
            manifest=self.manifest,
            container_number="YARD1234568",
            cargo_description="Second container",
            gross_weight_tons=Decimal("10.000"),
            declared_value=Decimal("300000.00"),
            origin_country="Pakistan",
            destination="Lahore",
            status=Container.Status.ARRIVED,
        )

        assign_container_to_slot(self.container.id, self.slot.id)
        assign_container_to_slot(second_container.id, self.slot.id)

        self.assertEqual(
            self.slot.containers.count(),
            2,
        )

        self.slot.refresh_from_db()
        self.assertEqual(
            self.slot.status,
            YardSlot.Status.OCCUPIED,
        )

    def test_slot_rejects_container_when_capacity_is_reached(self):
        second_container = Container.objects.create(
            manifest=self.manifest,
            container_number="YARD1234568",
            cargo_description="Second container",
            gross_weight_tons=Decimal("10.000"),
            declared_value=Decimal("300000.00"),
            origin_country="Pakistan",
            destination="Lahore",
            status=Container.Status.ARRIVED,
        )

        assign_container_to_slot(self.container.id, self.slot.id)

        with self.assertRaises(ValidationError):
            assign_container_to_slot(second_container.id, self.slot.id)

        self.assertEqual(
            self.slot.containers.count(),
            1,
        )

