from netbox.api.routers import NetBoxRouter

from .views import ControllerDeviceViewSet, OpenInformControllerViewSet

router = NetBoxRouter()
router.register("controllers", OpenInformControllerViewSet)
router.register("devices", ControllerDeviceViewSet)

urlpatterns = router.urls
