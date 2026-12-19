from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BatchForm, InspectionForm
from .models import Batch, Inspection


def batch_list(request):
    batches = Batch.objects.order_by("batch_code")
    return render(request, "inspections/batches.html", {"batches": batches})


def batch_create(request):
    form = BatchForm(request.POST or None)
    if form.is_valid():
        batch = form.save()
        messages.success(request, "Batch %s registered." % batch.batch_code)
        return redirect("batch-detail", pk=batch.pk)
    return render(request, "inspections/register.html", {"form": form, "title": "Register batch"})


def batch_detail(request, pk):
    batch = get_object_or_404(Batch, pk=pk)
    return render(request, "inspections/batch.html", {"batch": batch})


def batch_edit(request, pk):
    batch = get_object_or_404(Batch, pk=pk)
    if batch.status != Batch.PENDING:
        messages.error(request, "Only batches waiting for their first inspection can be edited.")
        return redirect("batch-detail", pk=batch.pk)
    form = BatchForm(request.POST or None, instance=batch)
    if form.is_valid():
        form.save()
        messages.success(request, "Batch %s updated." % batch.batch_code)
        return redirect("batch-detail", pk=batch.pk)
    return render(request, "inspections/register.html", {"form": form, "title": "Edit batch " + batch.batch_code})


def batch_inspect(request, pk):
    batch = get_object_or_404(Batch, pk=pk)
    if not batch.can_inspect():
        messages.error(request, "Batch %s is %s and cannot be inspected." % (batch.batch_code, batch.status))
        return redirect("batch-detail", pk=batch.pk)
    form = InspectionForm(request.POST or None)
    if form.is_valid():
        data = form.cleaned_data
        inspection = Inspection(
            round_number=len(batch.inspections) + 1,
            inspected_on=data["inspected_on"],
            correct_cover=data["correct_cover"],
            readable_print=data["readable_print"],
            pages_ok=data["pages_ok"],
            pages_in_order=data["pages_in_order"],
            binding_ok=data["binding_ok"],
            no_loose_cuttings=data["no_loose_cuttings"],
            decision="",
        )
        # a critical failure beats a minor one
        if inspection.critical_failed():
            inspection.decision = Batch.REJECTED
        elif inspection.minor_failed():
            inspection.decision = Batch.REWORK
        else:
            inspection.decision = Batch.APPROVED
        batch.inspections.append(inspection)
        batch.status = inspection.decision
        batch.save()
        messages.info(request, "Inspection saved. Decision: %s." % batch.status)
        return redirect("batch-detail", pk=batch.pk)
    return render(request, "inspections/inspect.html", {"form": form, "batch": batch})


def batch_release(request, pk):
    batch = get_object_or_404(Batch, pk=pk)
    if request.method != "POST":
        messages.error(request, "A batch can only be released with the Release button.")
    elif batch.status != Batch.APPROVED:
        messages.error(request, "Only approved batches can be released.")
    else:
        batch.status = Batch.RELEASED
        batch.save()
        messages.success(request, "Batch %s released and locked." % batch.batch_code)
    return redirect("batch-detail", pk=batch.pk)
