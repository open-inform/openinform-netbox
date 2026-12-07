from django import forms
from netbox.forms import NetBoxModelForm
from utilities.forms.rendering import FieldSet

from .models import OpenInformController


class OpenInformControllerForm(NetBoxModelForm):
    api_token = forms.CharField(
        label="API token",
        required=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}, render_value=False),
        help_text="Bearer token used for read-only controller API requests.",
    )

    fieldsets = (
        FieldSet("name", "base_url", "api_token", "enabled", name="Controller"),
        FieldSet("verify_tls", "request_timeout", name="Connection"),
        FieldSet("tags", name="Tags"),
    )

    class Meta:
        model = OpenInformController
        fields = (
            "name",
            "base_url",
            "api_token",
            "verify_tls",
            "request_timeout",
            "enabled",
            "tags",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.api_token:
            self.fields[
                "api_token"
            ].help_text = "Leave blank to keep the current token. Enter a new token to replace it."

    def clean_api_token(self):
        token = self.cleaned_data.get("api_token", "")
        if not token and self.instance.pk:
            return self.instance.api_token
        return token

    def clean(self):
        cleaned_data = super().clean()
        if not cleaned_data.get("api_token"):
            self.add_error("api_token", "An API token is required.")
        return cleaned_data
