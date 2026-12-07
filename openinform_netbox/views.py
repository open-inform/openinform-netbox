from django.contrib import messages
from django.shortcuts import redirect
from netbox.object_actions import AddObject
from netbox.views import generic
from utilities.views import register_model_view

from .forms import OpenInformControllerForm
from .models import ControllerDevice, OpenInformController
from .services.client import OpenInformError
from .services.sync import SynchronizationError, sync_controller
from .tables import ControllerDeviceTable, OpenInformControllerTable


@register_model_view(OpenInformController, name="list", path="", detail=False)
class OpenInformControllerListView(generic.ObjectListView):
    queryset = OpenInformController.objects.all()
    table = OpenInformControllerTable
    actions = (AddObject,)


@register_model_view(OpenInformController)
class OpenInformControllerView(generic.ObjectView):
    queryset = OpenInformController.objects.all()
    template_name = "openinform_netbox/openinformcontroller.html"

    def get_extra_context(self, request, instance):
        table = ControllerDeviceTable(
            instance.devices.select_related("netbox_device").all(),
            exclude=("controller",),
        )
        table.configure(request)
        return {"devices_table": table}


@register_model_view(OpenInformController, name="add", detail=False)
@register_model_view(OpenInformController, name="edit")
class OpenInformControllerEditView(generic.ObjectEditView):
    queryset = OpenInformController.objects.all()
    form = OpenInformControllerForm


@register_model_view(OpenInformController, name="delete")
class OpenInformControllerDeleteView(generic.ObjectDeleteView):
    queryset = OpenInformController.objects.all()


class OpenInformControllerSyncView(generic.ObjectView):
    queryset = OpenInformController.objects.all()
    http_method_names = ("post", "options")

    def get_required_permission(self):
        return "openinform_netbox.change_openinformcontroller"

    def post(self, request, pk):
        controller = self.get_object(pk=pk)
        try:
            result = sync_controller(controller)
        except (OpenInformError, SynchronizationError) as exc:
            messages.error(request, f"OpenInform synchronization failed: {exc}")
        else:
            messages.success(
                request,
                f"Synchronized {result.device_count} devices: "
                f"{result.linked_count} linked, {result.ambiguous_count} ambiguous.",
            )
        return redirect(controller.get_absolute_url())


@register_model_view(ControllerDevice, name="list", path="", detail=False)
class ControllerDeviceListView(generic.ObjectListView):
    queryset = ControllerDevice.objects.select_related("controller", "netbox_device")
    table = ControllerDeviceTable
    actions = ()


@register_model_view(ControllerDevice)
class ControllerDeviceView(generic.ObjectView):
    queryset = ControllerDevice.objects.select_related("controller", "netbox_device")
    template_name = "openinform_netbox/controllerdevice.html"
    actions = ()
