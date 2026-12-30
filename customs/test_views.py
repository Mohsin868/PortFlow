
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from freight.models import FreightManifest, Container
from customs.models import CustomsDeclaration, CustomsDuty


User = get_user_model()


class CustomsViewTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_superuser(
            username="customs_admin_test",
            email="admin@test.com",
            password="TestPassword123!",
        )

        self.yard_operator = User.objects.create_user(
            username="customs_yard_test",
            password="TestPassword123!",
            role="yard_operator",
        )

    def create_approved_declaration(self):
        manifest = FreightManifest.objects.create(
            manifest_number="TEST-CUS-001",
            carrier_name="Test Carrier",
            origin="Karachi",
            destination="Lahore",
            created_by=self.admin,
        )

        container = Container.objects.create(
            manifest=manifest,
            container_number="TESTCONTAINER001",
            seal_number="TEST-SEAL-001",
            size_type="40ft",
            container_type="general",
            cargo_description="Test cargo",
            gross_weight_tons=Decimal("20.500"),
            declared_value=Decimal("750000.00"),
            origin_country="Pakistan",
            destination="Lahore",
        )

        return CustomsDeclaration.objects.create(
            container=container,
            declaration_number="TEST-DECL-001",
            goods_description="Test customs declaration",
            declared_value=Decimal("750000.00"),
            country_of_origin="Pakistan",
            customs_office="Lahore Dry Port",
            created_by=self.admin,
            status="approved",
        )

    def test_admin_can_view_declaration_register(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("customs:declaration_list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "customs/declaration_list.html",
        )

    def test_admin_can_open_declaration_form(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("customs:declaration_create")
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "customs/declaration_form.html",
        )

    def test_yard_operator_cannot_view_customs_register(self):
        self.client.force_login(self.yard_operator)

        response = self.client.get(
            reverse("customs:declaration_list")
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_can_open_duty_assessment_form(self):
        declaration = self.create_approved_declaration()
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse(
                "customs:duty_create",
                kwargs={"pk": declaration.pk},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "customs/duty_form.html",
        )

    def test_admin_can_assess_customs_duty(self):
        declaration = self.create_approved_declaration()
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse(
                "customs:duty_create",
                kwargs={"pk": declaration.pk},
            ),
            {
                "duty_type": CustomsDuty.DutyType.CUSTOMS_DUTY,
                "taxable_amount": "750000.00",
                "rate_percent": "10.000",
                "notes": "Automated view test",
            },
        )

        self.assertRedirects(
            response,
            reverse(
                "customs:declaration_detail",
                kwargs={"pk": declaration.pk},
            ),
        )

        duty = CustomsDuty.objects.get(declaration=declaration)

        self.assertEqual(duty.amount, Decimal("75000.00"))
        self.assertEqual(duty.assessed_by, self.admin)
