
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Yard, YardZone, YardSlot


class YardModelTests(TestCase):

    def setUp(self):
        self.yard = Yard.objects.create(
            name="Test Dry Port",
            code="TEST-MAIN",
            location="Lahore, Pakistan",
        )

        self.zone = YardZone.objects.create(
            yard=self.yard,
            name="Import Storage",
            code="TEST-IMP",
            zone_type=YardZone.ZoneType.IMPORT,
        )

    def test_yard_creation(self):
        self.assertEqual(self.yard.name, "Test Dry Port")
        self.assertEqual(self.yard.code, "TEST-MAIN")
        self.assertTrue(self.yard.is_active)

    def test_yard_string_representation(self):
        self.assertEqual(
            str(self.yard),
            "Test Dry Port (TEST-MAIN)",
        )

    def test_zone_creation(self):
        self.assertEqual(self.zone.yard, self.yard)
        self.assertEqual(
            self.zone.zone_type,
            YardZone.ZoneType.IMPORT,
        )

    def test_zone_string_representation(self):
        self.assertEqual(
            str(self.zone),
            "TEST-MAIN - Import Storage",
        )

    def test_duplicate_yard_name_is_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Yard.objects.create(
                    name="Test Dry Port",
                    code="OTHER",
                    location="Lahore",
                )

    def test_duplicate_yard_code_is_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Yard.objects.create(
                    name="Another Yard",
                    code="TEST-MAIN",
                    location="Lahore",
                )

    def test_duplicate_zone_code_in_same_yard_is_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                YardZone.objects.create(
                    yard=self.yard,
                    name="Another Import Zone",
                    code="TEST-IMP",
                )

    def test_same_zone_code_in_different_yard_is_allowed(self):
        another_yard = Yard.objects.create(
            name="Second Dry Port",
            code="SECOND",
            location="Karachi, Pakistan",
        )

        another_zone = YardZone.objects.create(
            yard=another_yard,
            name="Import Storage",
            code="TEST-IMP",
        )

        self.assertEqual(another_zone.code, self.zone.code)

    def test_slot_creation(self):
        slot = YardSlot.objects.create(
            zone=self.zone,
            code="IMP-A01",
            capacity=1,
        )

        self.assertEqual(slot.zone, self.zone)
        self.assertEqual(slot.status, YardSlot.Status.AVAILABLE)
        self.assertEqual(slot.capacity, 1)

    def test_slot_string_representation(self):
        slot = YardSlot.objects.create(
            zone=self.zone,
            code="IMP-A01",
        )

        self.assertEqual(
            str(slot),
            "TEST-IMP - IMP-A01",
        )

    def test_duplicate_slot_code_in_same_zone_is_rejected(self):
        YardSlot.objects.create(
            zone=self.zone,
            code="IMP-A01",
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                YardSlot.objects.create(
                    zone=self.zone,
                    code="IMP-A01",
                )

    def test_same_slot_code_in_different_zones_is_allowed(self):
        another_zone = YardZone.objects.create(
            yard=self.yard,
            name="Export Storage",
            code="TEST-EXP",
            zone_type=YardZone.ZoneType.EXPORT,
        )

        first_slot = YardSlot.objects.create(
            zone=self.zone,
            code="A01",
        )

        second_slot = YardSlot.objects.create(
            zone=another_zone,
            code="A01",
        )

        self.assertEqual(first_slot.code, second_slot.code)

    def test_yard_deletion_is_protected_by_zone(self):
        with self.assertRaises(Exception):
            with transaction.atomic():
                self.yard.delete()

    def test_zone_deletion_is_protected_by_slot(self):
        YardSlot.objects.create(
            zone=self.zone,
            code="IMP-A01",
        )

        with self.assertRaises(Exception):
            with transaction.atomic():
                self.zone.delete()
