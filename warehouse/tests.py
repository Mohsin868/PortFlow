
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from customs.models import CustomsDeclaration, CustomsHold
from freight.models import Container, FreightManifest
from yard.models import Yard, YardZone, YardSlot

from .models import (
    StorageLocation,
    Warehouse,
    WarehouseReceipt,
    WarehouseZone,
)
from .services import receive_container, store_container


User = get_user_model()


class WarehouseServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="warehouse_test",
            password="test-password-123",
        )

        self.yard = Yard.objects.create(
            name="Test Yard",
            code="TEST-YARD",
            location="Lahore",
        )

        self.yard_zone = YardZone.objects.create(
            yard=self.yard,
            name="General",
            code="TEST-GEN",
        )

        self.yard_slot = YardSlot.objects.create(
            zone=self.yard_zone,
            code="TEST-A01",
            capacity=100,
        )

        self.manifest = FreightManifest.objects.create(
            manifest_number="TEST-WH-001",
            carrier_name="Test Carrier",
            origin="Karachi",
            destination="Lahore",
            created_by=self.user,
            status=FreightManifest.Status.PROCESSING,
        )

        self.container = Container.objects.create(
            manifest=self.manifest,
            container_number="TESTWH123456",
            seal_number="SEAL-WH-001",
            size_type="40ft",
            container_type="general",
            cargo_description="General cargo",
            gross_weight_tons=Decimal("20.500"),
            declared_value=Decimal("500000.00"),
            origin_country="Pakistan",
            destination="Lahore",
            yard_slot=self.yard_slot,
            status=Container.Status.IN_YARD,
        )

        self.declaration = CustomsDeclaration.objects.create(
            container=self.container,
            declaration_number="TEST-CUS-WH-001",
            goods_description="General cargo",
            declared_value=Decimal("500000.00"),
            currency="PKR",
            country_of_origin="Pakistan",
            customs_office="Lahore Dry Port",
            status=CustomsDeclaration.Status.APPROVED,
            created_by=self.user,
        )

        self.warehouse = Warehouse.objects.create(
            name="Test Warehouse",
            code="TEST-WH",
            location="Lahore",
        )

        self.zone = WarehouseZone.objects.create(
            warehouse=self.warehouse,
            name="General Cargo",
            code="TEST-ZONE",
        )

        self.location = StorageLocation.objects.create(
            zone=self.zone,
            location_code="TEST-WH-A01",
            capacity_tons=Decimal("100.00"),
        )

    def test_receive_approved_yard_container(self):
        receipt = receive_container(
            self.container.pk,
            self.location.pk,
            self.user,
        )

        self.assertEqual(receipt.status, WarehouseReceipt.Status.RECEIVED)
        self.assertEqual(receipt.container, self.container)

        self.location.refresh_from_db()

        self.assertEqual(
            self.location.status,
            StorageLocation.Status.OCCUPIED,
        )

    def test_reject_container_without_customs_approval(self):
        self.declaration.status = CustomsDeclaration.Status.UNDER_REVIEW
        self.declaration.save()

        with self.assertRaises(ValidationError):
            receive_container(
                self.container.pk,
                self.location.pk,
                self.user,
            )

    def test_reject_container_with_active_customs_hold(self):
        CustomsHold.objects.create(
            declaration=self.declaration,
            reason="Test customs hold",
            imposed_by=self.user,
        )

        with self.assertRaises(ValidationError):
            receive_container(
                self.container.pk,
                self.location.pk,
                self.user,
            )

    def test_reject_container_without_yard_assignment(self):
        self.container.yard_slot = None
        self.container.save()

        with self.assertRaises(ValidationError):
            receive_container(
                self.container.pk,
                self.location.pk,
                self.user,
            )

    def test_reject_insufficient_storage_capacity(self):
        self.location.capacity_tons = Decimal("10.00")
        self.location.save()

        with self.assertRaises(ValidationError):
            receive_container(
                self.container.pk,
                self.location.pk,
                self.user,
            )

    def test_reject_duplicate_warehouse_receipt(self):
        receive_container(
            self.container.pk,
            self.location.pk,
            self.user,
        )

        with self.assertRaises(ValidationError):
            receive_container(
                self.container.pk,
                self.location.pk,
                self.user,
            )

    def test_store_received_container(self):
        receipt = receive_container(
            self.container.pk,
            self.location.pk,
            self.user,
        )

        stored = store_container(receipt.pk)

        self.assertEqual(
            stored.status,
            WarehouseReceipt.Status.STORED,
        )

    def test_reject_storing_already_stored_container(self):
        receipt = receive_container(
            self.container.pk,
            self.location.pk,
            self.user,
        )

        store_container(receipt.pk)

        with self.assertRaises(ValidationError):
            store_container(receipt.pk)
