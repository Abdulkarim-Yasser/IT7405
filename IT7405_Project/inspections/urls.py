from django.urls import path, re_path

from . import views

urlpatterns = [
    path("", views.batch_list, name="batch-list"),
    path("batches/new/", views.batch_create, name="batch-create"),
    re_path(r"^batches/(?P<pk>[0-9a-f]{24})/$", views.batch_detail, name="batch-detail"),
    re_path(r"^batches/(?P<pk>[0-9a-f]{24})/edit/$", views.batch_edit, name="batch-edit"),
    re_path(r"^batches/(?P<pk>[0-9a-f]{24})/inspect/$", views.batch_inspect, name="batch-inspect"),
    re_path(r"^batches/(?P<pk>[0-9a-f]{24})/release/$", views.batch_release, name="batch-release"),
]
