from django.urls import include, path
from utilities.urls import get_model_urls

from . import views

urlpatterns = [
    path(
        "controllers/",
        include(get_model_urls("openinform_netbox", "openinformcontroller", detail=False)),
    ),
    path(
        "controllers/<int:pk>/sync/",
        views.OpenInformControllerSyncView.as_view(),
        name="openinformcontroller_sync",
    ),
    path(
        "controllers/<int:pk>/",
        include(get_model_urls("openinform_netbox", "openinformcontroller")),
    ),
    path(
        "devices/",
        include(get_model_urls("openinform_netbox", "controllerdevice", detail=False)),
    ),
    path(
        "devices/<int:pk>/",
        include(get_model_urls("openinform_netbox", "controllerdevice")),
    ),
]
