from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory, TestCase, override_settings

from .decorators import (
    permission_required,
    any_permission_required,
    all_permissions_required,
)
from .permissions import (
    user_has_permission,
    user_has_any_permission,
    user_has_all_permissions,
)


User = get_user_model()


@override_settings(LOGIN_URL="/accounts/login/")
class RBACPermissionTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()

        self.freight_operator = User.objects.create_user(
            username="freight_test",
            password="TestPassword123!",
            role=User.Role.FREIGHT_OPERATOR,
        )

        self.customs_inspector = User.objects.create_user(
            username="customs_test",
            password="TestPassword123!",
            role=User.Role.CUSTOMS_INSPECTOR,
        )

        self.financial_officer = User.objects.create_user(
            username="finance_test",
            password="TestPassword123!",
            role=User.Role.FINANCIAL_OFFICER,
        )

        self.admin = User.objects.create_user(
            username="admin_test",
            password="TestPassword123!",
            role=User.Role.ADMINISTRATOR,
            is_superuser=True,
            is_staff=True,
        )

        self.inactive_user = User.objects.create_user(
            username="inactive_test",
            password="TestPassword123!",
            role=User.Role.FREIGHT_OPERATOR,
            is_active=False,
        )

    def make_request(self, user, path="/protected/"):
        request = self.factory.get(path)
        request.user = user
        return request

    def test_freight_operator_has_manifest_permission(self):
        self.assertTrue(
            user_has_permission(
                self.freight_operator,
                "freight.create_manifest",
            )
        )

    def test_freight_operator_cannot_verify_payment(self):
        self.assertFalse(
            user_has_permission(
                self.freight_operator,
                "finance.verify_payment",
            )
        )

    def test_customs_inspector_can_record_inspection(self):
        self.assertTrue(
            user_has_permission(
                self.customs_inspector,
                "customs.record_inspection",
            )
        )

    def test_customs_inspector_cannot_clear_customs(self):
        self.assertFalse(
            user_has_permission(
                self.customs_inspector,
                "customs.clear_customs",
            )
        )

    def test_financial_officer_can_verify_payment(self):
        self.assertTrue(
            user_has_permission(
                self.financial_officer,
                "finance.verify_payment",
            )
        )

    def test_financial_officer_cannot_issue_gate_pass(self):
        self.assertFalse(
            user_has_permission(
                self.financial_officer,
                "gate.issue_pass",
            )
        )

    def test_superuser_has_operational_permissions(self):
        self.assertTrue(
            user_has_permission(
                self.admin,
                "gate.issue_pass",
            )
        )

    def test_inactive_user_is_denied(self):
        self.assertFalse(
            user_has_permission(
                self.inactive_user,
                "freight.create_manifest",
            )
        )

    def test_anonymous_user_is_denied(self):
        self.assertFalse(
            user_has_permission(
                AnonymousUser(),
                "freight.view_manifest",
            )
        )

    def test_unknown_permission_is_denied(self):
        self.assertFalse(
            user_has_permission(
                self.freight_operator,
                "unknown.permission",
            )
        )

    def test_any_permission_helper(self):
        self.assertTrue(
            user_has_any_permission(
                self.financial_officer,
                [
                    "finance.verify_payment",
                    "customs.record_inspection",
                ],
            )
        )

    def test_all_permissions_helper(self):
        self.assertTrue(
            user_has_all_permissions(
                self.freight_operator,
                [
                    "freight.view_manifest",
                    "freight.create_manifest",
                ],
            )
        )

    def test_all_permissions_helper_denies_missing_permission(self):
        self.assertFalse(
            user_has_all_permissions(
                self.freight_operator,
                [
                    "freight.create_manifest",
                    "finance.verify_payment",
                ],
            )
        )

    def test_permission_decorator_allows_authorized_user(self):
        @permission_required("freight.create_manifest")
        def protected_view(request):
            return HttpResponse("Access granted")

        response = protected_view(
            self.make_request(self.freight_operator)
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"Access granted")

    def test_permission_decorator_denies_wrong_role(self):
        @permission_required("finance.verify_payment")
        def protected_view(request):
            return HttpResponse("Access granted")

        with self.assertRaises(PermissionDenied):
            protected_view(
                self.make_request(self.freight_operator)
            )

    def test_permission_decorator_redirects_anonymous_user(self):
        @permission_required("freight.view_manifest")
        def protected_view(request):
            return HttpResponse("Access granted")

        response = protected_view(
            self.make_request(AnonymousUser())
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_any_permission_decorator_allows_matching_role(self):
        @any_permission_required(
            "finance.verify_payment",
            "customs.record_inspection",
        )
        def protected_view(request):
            return HttpResponse("Access granted")

        response = protected_view(
            self.make_request(self.financial_officer)
        )

        self.assertEqual(response.status_code, 200)

    def test_all_permission_decorator_requires_every_permission(self):
        @all_permissions_required(
            "freight.create_manifest",
            "finance.verify_payment",
        )
        def protected_view(request):
            return HttpResponse("Access granted")

        with self.assertRaises(PermissionDenied):
            protected_view(
                self.make_request(self.freight_operator)
            )

    def test_unknown_permission_is_rejected_by_decorator(self):
        with self.assertRaises(ValueError):
            permission_required("unknown.permission")
