
from django import forms

from customs.models import CustomsDeclaration

from .models import Invoice, Payment, PaymentVerification


class InvoiceForm(forms.ModelForm):

    class Meta:
        model = Invoice
        fields = ("due_date", "notes")

        widgets = {
            "due_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "notes": forms.Textarea(
                attrs={"rows": 3}
            ),
        }


class PaymentForm(forms.ModelForm):

    class Meta:
        model = Payment
        fields = (
            "reference_number",
            "amount",
            "payment_method",
            "payment_date",
            "notes",
        )

        widgets = {
            "payment_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "amount": forms.NumberInput(
                attrs={
                    "min": "0.01",
                    "step": "0.01",
                }
            ),
            "notes": forms.Textarea(
                attrs={"rows": 3}
            ),
        }


class PaymentVerificationForm(forms.Form):

    decision = forms.ChoiceField(
        choices=PaymentVerification.Decision.choices,
        widget=forms.Select(),
    )

    notes = forms.CharField(
        widget=forms.Textarea(
            attrs={"rows": 4}
        ),
        min_length=3,
        max_length=2000,
    )
