"""UI & Asset Verification: Offscreen PySide6 Panel Boot + JSON/XML Asset Validation."""
from __future__ import annotations

import ast
import json
import os
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6 import QtWidgets

import hou

from karma_rt.controller import KarmaSessionController, SessionSnapshot
from karma_rt.ui import panel as panel_mod
from karma_rt.ui.icons import ALL_KARMART_ICONS, icon_file_path, load_qicon
from karma_rt.ui.panel import KarmaRTPanelWidget, _SnapshotCompareDialog, create_panel
from karma_rt.ui.radial_menu import generate_radial_menu_xml

ROOT = Path(__file__).resolve().parents[1]


class TestOffscreenUIAndAssets(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def test_package_json_and_houdini_xml_assets_valid(self) -> None:
        pkg = json.loads((ROOT / "karma_rt.json").read_text(encoding="utf-8"))
        self.assertIn("22.0", pkg["enable"])
        self.assertIn("23.0", pkg["enable"])
        self.assertNotIn("22.0.429", pkg["enable"], "Package must support ALL Houdini 22.0.* builds!")

        # Validate pypanel XML & embedded Python syntax
        pypanel_root = ET.parse(ROOT / "houdini" / "python_panels" / "karma_rt.pypanel").getroot()
        scripts = [el.text for el in pypanel_root.findall(".//script") if el.text]
        self.assertGreater(len(scripts), 0)
        for s in scripts:
            ast.parse(s)

        # Validate shelf XML & embedded Python syntax
        shelf_root = ET.parse(ROOT / "houdini" / "toolbar" / "karma_rt.shelf").getroot()
        shelf_scripts = [el.text for el in shelf_root.findall(".//script") if el.text]
        self.assertGreaterEqual(len(shelf_scripts), 8)
        for s in shelf_scripts:
            ast.parse(s)

        # Validate native Houdini 22 JSON radial menu & embedded Python syntax
        radial_text = (ROOT / "houdini" / "radialmenu" / "karma_rt_radial.radialmenu").read_text(encoding="utf-8")
        radial_doc = json.loads(radial_text)
        self.assertEqual(radial_doc["name"], "karma_rt_radial")
        self.assertEqual(radial_doc["pane"], "scene")
        self.assertEqual(radial_doc["type"], "submenu")
        self.assertEqual(len(radial_doc["items"]), 8)
        for item in radial_doc["items"].values():
            self.assertEqual(item["type"], "script_action")
            ast.parse(item["script"])
        self.assertEqual(radial_text.strip(), generate_radial_menu_xml().strip())

    def test_v31_100pct_icon_readiness_gate(self) -> None:
        referenced_icons: set[str] = set(ALL_KARMART_ICONS)

        # Panel icon
        pypanel_root = ET.parse(ROOT / "houdini" / "python_panels" / "karma_rt.pypanel").getroot()
        for iface in pypanel_root.findall(".//interface"):
            ico = iface.attrib.get("icon", "").strip()
            if ico:
                referenced_icons.add(ico)

        # Shelf icons
        shelf_root = ET.parse(ROOT / "houdini" / "toolbar" / "karma_rt.shelf").getroot()
        for tool in shelf_root.findall(".//tool"):
            ico = tool.attrib.get("icon", "").strip()
            if ico:
                referenced_icons.add(ico)

        # Radial menu icons
        radial_doc = json.loads((ROOT / "houdini" / "radialmenu" / "karma_rt_radial.radialmenu").read_text(encoding="utf-8"))
        for item in radial_doc["items"].values():
            ico = str(item.get("icon", "")).strip()
            if ico:
                referenced_icons.add(ico)

        for icon_name in sorted(referenced_icons):
            self.assertTrue(
                icon_name.startswith("karmart_"),
                f"Untrusted or missing Houdini stock icon '{icon_name}' found; use bundled karmart_* SVG!",
            )
            svg_path = icon_file_path(icon_name)
            self.assertTrue(svg_path.is_file(), f"Missing SVG asset for {icon_name}: {svg_path}")
            qicon = load_qicon(icon_name)
            self.assertFalse(qicon.isNull(), f"QIcon failed to load {icon_name}")
            pix = qicon.pixmap(24, 24)
            self.assertFalse(pix.isNull(), f"24x24 QPixmap is null for {icon_name}")

        pkg = json.loads((ROOT / "karma_rt.json").read_text(encoding="utf-8"))
        env_entries = pkg.get("env", [])
        icon_env = [e for e in env_entries if "HOUDINI_UI_ICON_PATH" in e]
        self.assertTrue(icon_env, "karma_rt.json must configure HOUDINI_UI_ICON_PATH")

    def test_pyside6_panel_offscreen_boot_and_controls(self) -> None:
        hou.hipFile.clear(suppress_save_prompt=True)
        ctrl = KarmaSessionController(hou_module=hou)
        panel = create_panel(controller=ctrl)
        self.assertIsInstance(panel, KarmaRTPanelWidget)
        self.assertIn("clay_headlight", panel.preset_buttons)
        self.assertTrue(hasattr(panel, "gpu_badge"))
        self.assertTrue(hasattr(panel, "focus_crop_combo"))
        self.assertTrue(hasattr(panel, "res_scale_combo"))
        self.assertTrue(hasattr(panel, "freeze_vp_btn"))
        self.assertTrue(hasattr(panel, "pin_stage_btn"))
        self.assertTrue(hasattr(panel, "solo_geo_btn"))
        self.assertTrue(hasattr(panel, "lighting_mode_combo"))
        self.assertTrue(hasattr(panel, "purpose_btn"))
        self.assertTrue(hasattr(panel, "ray_clamp_btn"))
        self.assertTrue(hasattr(panel, "payload_btn"))
        self.assertTrue(hasattr(panel, "bbox_btn"))
        self.assertTrue(hasattr(panel, "ab_compare_btn"))
        self.assertTrue(hasattr(panel, "apply_quick_fix_btn"))
        self.assertTrue(hasattr(panel, "warm_optix_btn"))
        self.assertTrue(hasattr(panel, "render_pass_combo"))
        self.assertTrue(hasattr(panel, "hero_rt_btn"))
        self.assertTrue(hasattr(panel, "materials_alert_bar"))
        self.assertTrue(hasattr(panel, "show_materials_btn"))
        self.assertTrue(hasattr(panel, "active_tweaks_bar"))
        self.assertTrue(hasattr(panel, "reset_tweaks_btn"))
        self.assertTrue(hasattr(panel, "boosters_drawer"))
        self.assertFalse(panel.hero_rt_btn.icon().isNull())
        for pid, pbtn in panel.preset_buttons.items():
            self.assertFalse(pbtn.icon().isNull(), f"Preset button {pid} missing icon")
        self.assertFalse(panel.restore_btn.icon().isNull())
        self.assertFalse(panel.emergency_reset_btn.icon().isNull())
        panel.show()
        self.app.processEvents()
        scroll_content = panel.findChild(QtWidgets.QWidget, "panelScrollContent")
        self.assertIsNotNone(scroll_content)
        self.assertLessEqual(
            scroll_content.minimumSizeHint().width(),
            305,
            f"Panel content min width too wide ({scroll_content.minimumSizeHint().width()}px); risks horizontal clipping!",
        )
        panel.boosters_drawer.set_expanded(True)
        self.app.processEvents()
        self.assertLessEqual(
            scroll_content.minimumSizeHint().width(),
            305,
            f"Expanded drawer min width too wide ({scroll_content.minimumSizeHint().width()}px)!",
        )
        panel.boosters_drawer.set_expanded(False)
        self.app.processEvents()
        self.assertGreaterEqual(
            panel.minimumWidth(),
            scroll_content.minimumSizeHint().width() + 28,
            "Outer panel minimumWidth must exceed scroll_content minWidth + scrollbar to prevent clipping!",
        )

        # Verify v3.1 Material Alert Bar & Active Tweaks Working-Memory strip react to Snapshot
        snap_alert = SessionSnapshot(
            state="ACTIVE_IDLE",
            observed_delegate="Karma XPU",
            active_preset_id="interactive_lookdev",
            override_active=True,
            materials_visible=False,
            materials_status_note="Materials OFF in viewport",
            active_tweaks=("Crop 50%", "Proxy"),
            vram_eviction_risk="OK",
            optix_cache_ready=True,
        )
        panel.apply_snapshot(snap_alert)
        self.app.processEvents()
        self.assertFalse(panel.materials_alert_bar.isHidden())
        self.assertFalse(panel.active_tweaks_bar.isHidden())
        self.assertIn("[2 active]", panel.boosters_drawer.toggle_button.text())

        # Verify zero CSS repolishes when applying identical snapshots (idle Auto-Turbo tick path)
        snap_test = SessionSnapshot(
            state="ACTIVE_IDLE",
            observed_delegate="Karma XPU",
            active_preset_id="live_draft",
            override_active=True,
            auto_turbo_enabled=True,
            vram_eviction_risk="OK",
            optix_cache_ready=True,
        )
        panel.apply_snapshot(snap_test)
        orig_repolish = panel_mod._repolish
        repolish_count = 0

        def _counting_repolish(widget):
            nonlocal repolish_count
            repolish_count += 1
            return orig_repolish(widget)

        panel_mod._repolish = _counting_repolish
        try:
            panel.apply_snapshot(snap_test)
            self.assertEqual(repolish_count, 0, "Applying identical snapshot must trigger 0 CSS repolishes!")
        finally:
            panel_mod._repolish = orig_repolish

        # Verify A/B Snapshot Compare dialog instantiates cleanly in offscreen Qt6
        dlg = _SnapshotCompareDialog(
            entries=[
                {"path": "nonexistent_a.png", "preset_id": "live_draft", "lighting_mode": "scene", "resolution_scale": 1.0},
                {"path": "nonexistent_b.png", "preset_id": "clay_headlight", "lighting_mode": "headlight", "resolution_scale": 0.5},
            ],
            parent=panel,
        )
        self.app.processEvents()
        dlg.close()
        dlg.deleteLater()

        # Exercise Doctor, Emergency Reset, and Clean Teardown safely in headless hython
        report = panel.run_preflight_doctor()
        self.app.processEvents()
        self.assertIn("22.0", report.houdini_version)

        panel._on_emergency_reset_clicked()
        self.app.processEvents()

        panel.close()
        panel.deleteLater()
        self.app.processEvents()


if __name__ == "__main__":
    unittest.main()
