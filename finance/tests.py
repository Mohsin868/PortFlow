
from datetime import date
from decimal import Decimal

from django.urls import reverse
from accounts.models import User

from django.core.exceptions import ValidationError
from django.test import TestCase

from accounts.models import User
from customs.models import CustomsDeclaration, CustomsDuty
from freight.models import Container, FreightManifest

from .models import Invoice, Payment, PaymentVerification
from .services import create_invoice, record_payment, verify_payment


class FinanceServiceTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="finance_test",
            password="test-password-123",
            role=User.Role.FINANCIAL_OFFICER,
        )

        self.manifest = FreightManifest.objects.create(
            manifest_number="FIN-TEST-001",
            carrier_name="Finance Test Carrier",
            origin="Karachi",
            destination="Lahore",
            created_by=self.user,
        )

        self.container = Container.objects.create(
            manifest=self.manifest,
            container_number="FINTEST1234567",
            seal_number="FIN-SEAL-001",
            size_type="40ft",
            container_type="general",
            cargo_description="Finance test cargo",
            gross_weight_tons=Decimal("10.000"),
            declared_value=Decimal("100000.00"),
            origin_country="Pakistan",
            destination="Lahore",
        )

        self.declaration = CustomsDeclaration.objects.create(
            container=self.container,
            declaration_number="FIN-CUS-001",
            goods_description="Finance test goods",
            declared_value=Decimal("100000.00"),
            currency="PKR",
            country_of_origin="Pakistan",
            customs_office="Lahore Dry Port",
            status=CustomsDeclaration.Status.APPROVED,
            created_by=self.user,
        )

        CustomsDuty.objects.create(
            declaration=self.declaration,
            duty_type=CustomsDuty.DutyType.CUSTOMS_DUTY,
            taxable_amount=Decimal("100000.00"),
            rate_percent=Decimal("10.00"),
            amount=Decimal("10000.00"),
            currency="PKR",
            assessed_by=self.user,
        )

        self.invoice = create_invoice(
            declaration_id=self.declaration.pk,
            user=self.user,
        )

    def test_invoice_created_from_customs_duties(self):
        self.assertEqual(
            self.invoice.total_amount,
            Decimal("10000.00"),
        )
        self.assertEqual(
            self.invoice.status,
            Invoice.Status.ISSUED,
        )

    def test_duplicate_invoice_is_rejected(self):
        with self.assertRaises(ValidationError):
            create_invoice(
                declaration_id=self.declaration.pk,
                user=self.user,
            )

    def test_payment_can_be_recorded(self):
        payment = record_payment(
            invoice_id=self.invoice.pk,
            reference_number="FIN-PAY-001",
            amount=Decimal("4000.00"),
            payment_method=Payment.Method.BANK_TRANSFER,
            payment_date=date.today(),
            user=self.user,
        )

        self.assertEqual(payment.status, Payment.Status.PENDING)

    def test_verified_partial_payment_updates_invoice(self):
        payment = record_payment(
            invoice_id=self.invoice.pk,
            reference_number="FIN-PAY-002",
            amount=Decimal("4000.00"),
            payment_method=Payment.Method.BANK_TRANSFER,
            payment_date=date.today(),
            user=self.user,
        )

        verify_payment(
            payment_id=payment.pk,
            user=self.user,
            decision=PaymentVerification.Decision.VERIFIED,
            notes="Bank transfer verified.",
        )

        self.invoice.refresh_from_db()

        self.assertEqual(
            self.invoice.status,
            Invoice.Status.PARTIALLY_PAID,
        )

    def test_full_payment_marks_invoice_paid(self):
        payment = record_payment(
            invoice_id=self.invoice.pk,
            reference_number="FIN-PAY-003",
            amount=Decimal("10000.00"),
            payment_method=Payment.Method.BANK_TRANSFER,
            payment_date=date.today(),
            user=self.user,
        )

        verify_payment(
            payment_id=payment.pk,
            user=self.user,
            decision=PaymentVerification.Decision.VERIFIED,
            notes="Full payment verified.",
        )

        self.invoice.refresh_from_db()

        self.assertEqual(
            self.invoice.status,
            Invoice.Status.PAID,
        )

    def test_overpayment_is_rejected(self):
        with self.assertRaises(ValidationError):
            record_payment(
                invoice_id=self.invoice.pk,
                reference_number="FIN-PAY-004",
                amount=Decimal("10001.00"),
                payment_method=Payment.Method.BANK_TRANSFER,
                payment_date=date.today(),
                user=self.user,
            )

    def test_pending_payments_reserve_balance(self):
        record_payment(
            invoice_id=self.invoice.pk,
            reference_number="FIN-PAY-005",
            amount=Decimal("7000.00"),
            payment_method=Payment.Method.BANK_TRANSFER,
            payment_date=date.today(),
            user=self.user,
        )

        with self.assertRaises(ValidationError):
            record_payment(
                invoice_id=self.invoice.pk,
                reference_number="FIN-PAY-006",
                amount=Decimal("4000.00"),
                payment_method=Payment.Method.CASH,
                payment_date=date.today(),
                user=self.user,
            )

    
    def test_rejected_payment_does_not_reduce_balance(self):
        payment = record_payment(
            invoice_id=self.invoice.pk,
            reference_number="FIN-PAY-007",
            amount=Decimal("4000.00"),
            payment_method=Payment.Method.CASH,
            payment_date=date.today(),
            user=self.user,
        )

        verify_payment(
            payment_id=payment.pk,
            user=self.user,
            decision=PaymentVerification.Decision.REJECTED,
            notes="Payment receipt was invalid.",
        )

        payment.refresh_from_db()
        self.invoice.refresh_from_db()

        self.assertEqual(
            self.invoice.status,
            Invoice.Status.ISSUED,
        )

        self.assertEqual(
            payment.status,
            Payment.Status.REJECTED,
        )


class FinanceViewTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="finance_admin",
            password="test-password-123",
            role=User.Role.ADMINISTRATOR,
        )

        self.officer = User.objects.create_user(
            username="finance_officer",
            password="test-password-123",
            role=User.Role.FINANCIAL_OFFICER,
        )

        self.yard_operator = User.objects.create_user(
            username="finance_yard",
            password="test-password-123",
            role=User.Role.YARD_OPERATOR,
        )

    def test_admin_can_view_invoice_register(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("finance:invoice_list")
        )

        self.assertEqual(response.status_code, 200)

    def test_financial_officer_can_view_invoice_register(self):
        self.client.force_login(self.officer)

        response = self.client.get(
            reverse("finance:invoice_list")
        )

        self.assertEqual(response.status_code, 200)

    def test_yard_operator_cannot_view_invoice_register(self):
        self.client.force_login(self.yard_operator)

        response = self.client.get(
            reverse("finance:invoice_list")
        )

        self.assertEqual(response.status_code, 403)

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(
            reverse("finance:invoice_list")
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)
