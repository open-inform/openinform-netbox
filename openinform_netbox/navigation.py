from netbox.plugins import PluginMenuItem

menu_items = (
    PluginMenuItem(
        link="plugins:openinform_netbox:openinformcontroller_list",
        link_text="OpenInform controllers",
        permissions=("openinform_netbox.view_openinformcontroller",),
    ),
    PluginMenuItem(
        link="plugins:openinform_netbox:controllerdevice_list",
        link_text="OpenInform devices",
        permissions=("openinform_netbox.view_controllerdevice",),
    ),
)
