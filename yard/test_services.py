
from django.test import TestCase

from yard.models import Yard, YardZone, YardSlot
from yard.services import get_yard_capacity


class YardCapacityServiceTests(TestCase):

    def setUp(self):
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

    def create_slot(self, code, status):
        return YardSlot.objects.create(
            zone=self.zone,
            code=code,
            status=status,
        )

    def test_empty_yard_capacity(self):
        result = get_yard_capacity(self.yard)

        self.assertEqual(result["total_slots"], 0)
        self.assertEqual(result["available_slots"], 0)
        self.assertEqual(result["utilization_percentage"], 0)

    def test_all_slots_available(self):
        for number in range(1, 4):
            self.create_slot(
                f"SLOT-{number}",
                YardSlot.Status.AVAILABLE,
            )

        result = get_yard_capacity(self.yard)

        self.assertEqual(result["total_slots"], 3)
        self.assertEqual(result["available_slots"], 3)
        self.assertEqual(result["occupied_slots"], 0)
        self.assertEqual(result["utilization_percentage"], 0)

    def test_slot_status_counts(self):
        self.create_slot("SLOT-01", YardSlot.Status.AVAILABLE)
        self.create_slot("SLOT-02", YardSlot.Status.OCCUPIED)
        self.create_slot("SLOT-03", YardSlot.Status.BLOCKED)
        self.create_slot("SLOT-04", YardSlot.Status.MAINTENANCE)

        result = get_yard_capacity(self.yard)

        self.assertEqual(result["total_slots"], 4)
        self.assertEqual(result["available_slots"], 1)
        self.assertEqual(result["occupied_slots"], 1)
        self.assertEqual(result["blocked_slots"], 1)
        self.assertEqual(result["maintenance_slots"], 1)

    def test_utilization_percentage(self):
        self.create_slot("SLOT-01", YardSlot.Status.OCCUPIED)
        self.create_slot("SLOT-02", YardSlot.Status.OCCUPIED)
        self.create_slot("SLOT-03", YardSlot.Status.AVAILABLE)
        self.create_slot("SLOT-04", YardSlot.Status.AVAILABLE)

        result = get_yard_capacity(self.yard)

        self.assertEqual(result["utilization_percentage"], 50.0)

    def test_capacity_belongs_to_correct_yard(self):
        another_yard = Yard.objects.create(
            name="Another Dry Port",
            code="TEST-02",
            location="Karachi",
        )

        another_zone = YardZone.objects.create(
            yard=another_yard,
            name="Export Zone",
            code="EXP-TEST",
        )

        YardSlot.objects.create(
            zone=another_zone,
            code="OTHER-01",
            status=YardSlot.Status.OCCUPIED,
        )

        self.create_slot("SLOT-01", YardSlot.Status.AVAILABLE)

        result = get_yard_capacity(self.yard)

        self.assertEqual(result["total_slots"], 1)
        self.assertEqual(result["available_slots"], 1)
        self.assertEqual(result["occupied_slots"], 0)
