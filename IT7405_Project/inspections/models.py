from django.db import models
from django_mongodb_backend.fields import EmbeddedModelArrayField, EmbeddedModelField
from django_mongodb_backend.models import EmbeddedModel


class Product(models.Model):
    name = models.CharField(max_length=100, unique=True)
    notebook_size = models.CharField(max_length=20)
    pages = models.IntegerField()

    def __str__(self):
        return self.name


# one-to-one, stored inside the batch
class ProductionDetails(EmbeddedModel):
    production_line = models.CharField(max_length=30)
    production_date = models.DateField()


# one-to-many, stored in the batch's inspections list
class Inspection(EmbeddedModel):
    round_number = models.IntegerField()
    inspected_on = models.DateField()
    # critical checks
    correct_cover = models.BooleanField()
    readable_print = models.BooleanField()
    pages_ok = models.BooleanField()
    # minor checks
    pages_in_order = models.BooleanField()
    binding_ok = models.BooleanField()
    no_loose_cuttings = models.BooleanField()
    decision = models.CharField(max_length=30)

    def critical_failed(self):
        return not (self.correct_cover and self.readable_print and self.pages_ok)

    def minor_failed(self):
        return not (self.pages_in_order and self.binding_ok and self.no_loose_cuttings)


class Batch(models.Model):
    PENDING = "Pending Inspection"
    REWORK = "Rework Required"
    REJECTED = "Rejected"
    APPROVED = "Approved"
    RELEASED = "Released"

    batch_code = models.CharField(max_length=20, unique=True)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    customer = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField()
    details = EmbeddedModelField(ProductionDetails)
    inspections = EmbeddedModelArrayField(Inspection, default=list, blank=True)
    status = models.CharField(max_length=30, default=PENDING)

    def __str__(self):
        return self.batch_code

    def can_inspect(self):
        return self.status in (self.PENDING, self.REWORK)
