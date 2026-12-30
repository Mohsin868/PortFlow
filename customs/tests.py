
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase

from accounts.models import User
from freight.models import FreightManifest, Container


from .models import (
    CustomsDeclaration,
    CustomsInspection,
    CustomsHold,
    CustomsDuty,
)


from .services import (
    submit_declaration,
    start_declaration_review,
    approve_declaration,
    place_customs_hold,
    release_customs_hold,
    assess_customs_duty,
)


class CustomsServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="customs_test",
            password="TestPassword123!",
            role=User.Role.CUSTOMS_INSPECTOR,
        )

        self.manifest = FreightManifest.objects.create(
            manifest_number="CUSTOMS-TEST-001",
            transport_mode="rail",
            carrier_name="Test Carrier",
            origin="Karachi",
            destination="Lahore",
            created_by=self.user,
        )

        self.container = Container.objects.create(
            manifest=self.manifest,
            container_number="CSTM1234567",
            cargo_description="Test merchandise",
            gross_weight_tons=20.500,
            declared_value=750000,
            origin_country="Pakistan",
            destination="Lahore",
        )

        self.declaration = CustomsDeclaration.objects.create(
            container=self.container,
            declaration_number="DEC-TEST-001",
            goods_description="Test merchandise",
            declared_value=750000,
            country_of_origin="Pakistan",
            customs_office="Lahore Dry Port",
            created_by=self.user,
        )

    def create_passed_inspection(self):
        return CustomsInspection.objects.create(
            declaration=self.declaration,
            inspection_type=CustomsInspection.InspectionType.DOCUMENT,
            outcome=CustomsInspection.Outcome.PASSED,
            findings="Documents verified.",
            inspector=self.user,
        )

    def test_draft_declaration_can_be_submitted(self):
        declaration = submit_declaration(self.declaration.id)

        self.assertEqual(
            declaration.status,
            CustomsDeclaration.Status.SUBMITTED,
        )

        self.assertIsNotNone(declaration.submitted_at)

    def test_declaration_cannot_be_submitted_twice(self):
        submit_declaration(self.declaration.id)

        with self.assertRaises(ValidationError):
            submit_declaration(self.declaration.id)

    def test_submitted_declaration_can_enter_review(self):
        submit_declaration(self.declaration.id)

        declaration = start_declaration_review(
            self.declaration.id
        )

        self.assertEqual(
            declaration.status,
            CustomsDeclaration.Status.UNDER_REVIEW,
        )

    def test_draft_declaration_cannot_enter_review(self):
        with self.assertRaises(ValidationError):
            start_declaration_review(self.declaration.id)

    def test_declaration_cannot_be_approved_without_inspection(self):
        submit_declaration(self.declaration.id)
        start_declaration_review(self.declaration.id)

        with self.assertRaises(ValidationError):
            approve_declaration(self.declaration.id)

    def test_declaration_cannot_be_approved_with_failed_inspection(self):
        submit_declaration(self.declaration.id)
        start_declaration_review(self.declaration.id)

        CustomsInspection.objects.create(
            declaration=self.declaration,
            inspection_type=CustomsInspection.InspectionType.PHYSICAL,
            outcome=CustomsInspection.Outcome.FAILED,
            inspector=self.user,
        )

        with self.assertRaises(ValidationError):
            approve_declaration(self.declaration.id)

    def test_declaration_can_be_approved_after_passed_inspection(self):
        submit_declaration(self.declaration.id)
        start_declaration_review(self.declaration.id)
        self.create_passed_inspection()

        declaration = approve_declaration(self.declaration.id)

        self.assertEqual(
            declaration.status,
            CustomsDeclaration.Status.APPROVED,
        )

    def test_active_hold_prevents_declaration_approval(self):
        submit_declaration(self.declaration.id)
        start_declaration_review(self.declaration.id)
        self.create_passed_inspection()

        place_customs_hold(
            self.declaration.id,
            "Additional verification required.",
            self.user,
        )

        with self.assertRaises(ValidationError):
            approve_declaration(self.declaration.id)

    def test_customs_hold_can_be_released(self):
        hold = place_customs_hold(
            self.declaration.id,
            "Additional verification required.",
            self.user,
        )

        released_hold = release_customs_hold(
            hold.id,
            self.user,
            "Verification completed successfully.",
        )

        self.assertEqual(
            released_hold.status,
            CustomsHold.Status.RELEASED,
        )

        self.assertEqual(released_hold.resolved_by, self.user)
        self.assertIsNotNone(released_hold.resolved_at)

    def test_hold_cannot_be_released_without_resolution_notes(self):
        hold = place_customs_hold(
            self.declaration.id,
            "Additional verification required.",
            self.user,
        )

        with self.assertRaises(ValidationError):
            release_customs_hold(
                hold.id,
                self.user,
                "",
            )

    def test_released_hold_cannot_be_released_again(self):
        hold = place_customs_hold(
            self.declaration.id,
            "Additional verification required.",
            self.user,
        )

        release_customs_hold(
            hold.id,
            self.user,
            "Verification completed.",
        )

        with self.assertRaises(ValidationError):
            release_customs_hold(
                hold.id,
                self.user,
                "Trying again.",
            )

    
    def prepare_declaration_for_duty(self):
        submit_declaration(self.declaration.id)
        start_declaration_review(self.declaration.id)

    def test_customs_duty_is_calculated_correctly(self):
        self.prepare_declaration_for_duty()

        duty = assess_customs_duty(
            declaration_id=self.declaration.id,
            duty_type=CustomsDuty.DutyType.CUSTOMS_DUTY,
            taxable_amount="750000.00",
            rate_percent="10.000",
            user=self.user,
        )

        self.assertEqual(duty.amount, 75000)
        self.assertEqual(duty.currency, "PKR")
        self.assertEqual(duty.assessed_by, self.user)

    def test_customs_duty_rounds_amount_correctly(self):
        self.prepare_declaration_for_duty()

        duty = assess_customs_duty(
            declaration_id=self.declaration.id,
            duty_type=CustomsDuty.DutyType.SALES_TAX,
            taxable_amount="100.05",
            rate_percent="10.000",
            user=self.user,
        )

        
        self.assertEqual(duty.amount, Decimal("10.01"))


    def test_negative_taxable_amount_is_rejected(self):
        self.prepare_declaration_for_duty()

        with self.assertRaises(ValidationError):
            assess_customs_duty(
                declaration_id=self.declaration.id,
                duty_type=CustomsDuty.DutyType.CUSTOMS_DUTY,
                taxable_amount="-100",
                rate_percent="10",
                user=self.user,
            )

    def test_duty_rate_above_100_is_rejected(self):
        self.prepare_declaration_for_duty()

        with self.assertRaises(ValidationError):
            assess_customs_duty(
                declaration_id=self.declaration.id,
                duty_type=CustomsDuty.DutyType.CUSTOMS_DUTY,
                taxable_amount="100000",
                rate_percent="101",
                user=self.user,
            )

    def test_invalid_duty_type_is_rejected(self):
        self.prepare_declaration_for_duty()

        with self.assertRaises(ValidationError):
            assess_customs_duty(
                declaration_id=self.declaration.id,
                duty_type="invalid_type",
                taxable_amount="100000",
                rate_percent="10",
                user=self.user,
            )

    def test_duty_cannot_be_assessed_on_draft_declaration(self):
        with self.assertRaises(ValidationError):
            assess_customs_duty(
                declaration_id=self.declaration.id,
                duty_type=CustomsDuty.DutyType.CUSTOMS_DUTY,
                taxable_amount="100000",
                rate_percent="10",
                user=self.user,
            )

