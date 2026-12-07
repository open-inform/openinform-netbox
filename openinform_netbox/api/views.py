from netbox.api.viewsets import NetBoxModelViewSet
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.response import Response

from openinform_netbox.models import ControllerDevice, OpenInformController
from openinform_netbox.services.client import OpenInformError
from openinform_netbox.services.sync import SynchronizationError, sync_controller

from .serializers import ControllerDeviceSerializer, OpenInformControllerSerializer


class BadGateway(APIException):
    status_code = status.HTTP_502_BAD_GATEWAY
    default_detail = "The OpenInform controller request failed."
    default_code = "openinform_bad_gateway"


class OpenInformControllerViewSet(NetBoxModelViewSet):
    queryset = OpenInformController.objects.all()
    serializer_class = OpenInformControllerSerializer
    filterset_fields = ("name", "enabled", "last_sync_status")
    background_enabled = False

    @action(detail=True, methods=("patch",))
    def sync(self, request, pk=None):
        controller = self.get_object()
        try:
            result = sync_controller(controller)
        except SynchronizationError as exc:
            raise ValidationError(str(exc)) from exc
        except OpenInformError as exc:
            raise BadGateway(str(exc)) from exc
        return Response(
            {
                "status": "success",
                "device_count": result.device_count,
                "linked_count": result.linked_count,
                "ambiguous_count": result.ambiguous_count,
            }
        )


class ControllerDeviceViewSet(NetBoxModelViewSet):
    queryset = ControllerDevice.objects.select_related("controller", "netbox_device")
    serializer_class = ControllerDeviceSerializer
    filterset_fields = ("controller", "state", "netbox_device")
    http_method_names = ("get", "head", "options")
