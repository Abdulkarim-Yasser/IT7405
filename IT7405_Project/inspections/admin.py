from django.contrib import admin

from .models import Batch, Product


class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "notebook_size", "pages")


class BatchAdmin(admin.ModelAdmin):
    list_display = ("batch_code", "product", "customer", "quantity", "status")


admin.site.register(Product, ProductAdmin)
admin.site.register(Batch, BatchAdmin)
