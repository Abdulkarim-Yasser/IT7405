from datetime import date

from django import forms

from .models import Batch, ProductionDetails


def style_fields(form):
    for field in form.fields.values():
        if isinstance(field.widget, forms.CheckboxInput):
            field.widget.attrs["class"] = "form-check-input"
        elif isinstance(field.widget, forms.Select):
            field.widget.attrs["class"] = "custom-select"
        else:
            field.widget.attrs["class"] = "form-control"


class BatchForm(forms.ModelForm):
    quantity = forms.IntegerField(min_value=1)
    production_line = forms.CharField(max_length=30)
    production_date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))

    class Meta:
        model = Batch
        fields = ["product", "customer", "quantity"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            details = self.instance.details
            self.fields["production_line"].initial = details.production_line
            self.fields["production_date"].initial = details.production_date
        style_fields(self)

    def clean_production_date(self):
        production_date = self.cleaned_data["production_date"]
        if production_date > date.today():
            raise forms.ValidationError("Production date cannot be in the future.")
        return production_date

    def save(self, commit=True):
        batch = super().save(commit=False)
        batch.details = ProductionDetails(
            production_line=self.cleaned_data["production_line"],
            production_date=self.cleaned_data["production_date"],
        )
        if not batch.batch_code:
            number = Batch.objects.count() + 1
            # skip codes already used, e.g. after batches were deleted
            while Batch.objects.filter(batch_code="NB-%03d" % number).exists():
                number += 1
            batch.batch_code = "NB-%03d" % number
        if commit:
            batch.save()
        return batch


class InspectionForm(forms.Form):
    inspected_on = forms.DateField(
        initial=date.today, widget=forms.DateInput(attrs={"type": "date"})
    )
    correct_cover = forms.BooleanField(required=False, initial=True, label="Correct cover design printed")
    readable_print = forms.BooleanField(required=False, initial=True, label="All printed content is readable")
    pages_ok = forms.BooleanField(required=False, initial=True, label="No torn or wrongly cut pages")
    pages_in_order = forms.BooleanField(required=False, initial=True, label="Pages are in the correct order")
    binding_ok = forms.BooleanField(required=False, initial=True, label="Spiral binding fitted properly")
    no_loose_cuttings = forms.BooleanField(required=False, initial=True, label="Loose paper cuttings removed")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)

    def clean_inspected_on(self):
        inspected_on = self.cleaned_data["inspected_on"]
        if inspected_on > date.today():
            raise forms.ValidationError("Inspection date cannot be in the future.")
        return inspected_on
