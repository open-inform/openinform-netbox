import pathlib
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class PackagingTests(unittest.TestCase):
    def test_netbox_plugin_entry_point_is_declared(self):
        with (ROOT / "pyproject.toml").open("rb") as stream:
            project = tomllib.load(stream)

        entry_points = project["project"]["entry-points"]
        self.assertEqual(
            entry_points["netbox.plugins"]["openinform_netbox"],
            "openinform_netbox",
        )


if __name__ == "__main__":
    unittest.main()
