"""Progressive-disclosure PySide6 Python Panel for Houdini 22 KarmaRT.

Designed for Houdini 22 Solaris artists and TDs:
- Works identically under live Houdini 22 GUI and headless ``hython -offscreen``
  (``QT_QPA_PLATFORM=offscreen``, ``hou.isUIAvailable() == False``).
- Never blocks the Houdini UI thread or opens modal dialogs.
- Strictly reflects observed ``SessionSnapshot`` state with zero fabricated status.
- Cleans up listeners and Auto-Turbo ``QTimer`` deterministically on close/destroy.
"""

from __future__ import annotations

import importlib
import json
import sys
from typing import Any

from PySide6 import QtCore, QtGui, QtWidgets

from karma_rt.presets import (
    FOCUS_CROP_REGIONS,
    LIGHTING_DIAGNOSTIC_MODES,
    SUPPORTED_RESOLUTION_SCALES,
    get_presets,
)
from karma_rt.ui.icons import load_qicon


class _FallbackSessionState:
    """Fallback constants matching ``karma_rt.controller.SessionState`` verbatim."""

    UNINITIALIZED = "UNINITIALIZED"
    PREFLIGHT_CHECKING = "PREFLIGHT_CHECKING"
    UNAVAILABLE = "UNAVAILABLE"
    READY_OFF = "READY_OFF"
    PREVIEW_DIFF = "PREVIEW_DIFF"
    APPLYING_OVERRIDE = "APPLYING_OVERRIDE"
    ACTIVE_IDLE = "ACTIVE_IDLE"
    ACTIVE_TURBO_INTERACT = "ACTIVE_TURBO_INTERACT"
    ACTIVE_PAUSED = "ACTIVE_PAUSED"
    ACTIVE_DISK_RENDER_YIELD = "ACTIVE_DISK_RENDER_YIELD"
    RESTORING = "RESTORING"
    EXTERNAL_TAKEOVER = "EXTERNAL_TAKEOVER"
    DEGRADED = "DEGRADED"


class _FallbackKarmaSessionError(RuntimeError):
    """Fallback error type used only when ``karma_rt.controller`` is not yet loaded."""


def _controller_module() -> Any | None:
    existing = sys.modules.get("karma_rt.controller")
    if existing is not None:
        return existing
    try:
        return importlib.import_module("karma_rt.controller")
    except ImportError:
        return None


def _session_state_cls() -> Any:
    mod = _controller_module()
    if mod is not None and hasattr(mod, "SessionState"):
        return mod.SessionState
    return _FallbackSessionState


def _session_error_types() -> tuple[type[BaseException], ...]:
    mod = _controller_module()
    err_cls = getattr(mod, "KarmaSessionError", None) if mod is not None else None
    if isinstance(err_cls, type) and issubclass(err_cls, BaseException):
        return (err_cls, _FallbackKarmaSessionError)
    return (_FallbackKarmaSessionError,)


def _get_default_controller() -> Any:
    mod = _controller_module()
    if mod is None or not hasattr(mod, "get_controller"):
        raise _FallbackKarmaSessionError(
            "karma_rt.controller.get_controller() is not available."
        )
    return mod.get_controller()


_PRESET_BUTTON_SPECS: tuple[tuple[str, str, str], ...] = (
    ("live_draft", "Live Draft\n9 spp", "Karma XPU"),
    ("interactive_lookdev", "Lookdev\n36 spp", "Karma XPU"),
    ("final_parity", "Final Parity\nFull 1:1", "Karma XPU"),
    ("vulkan_layout", "Vulkan\nHoudini VK", "Houdini VK"),
    ("clay_headlight", "Clay / Headlight AO", "Karma XPU"),
)

_PRESET_ICON_NAMES: dict[str, str] = {
    "live_draft": "karmart_draft_bolt",
    "interactive_lookdev": "karmart_lookdev_mat",
    "final_parity": "karmart_final_target",
    "vulkan_layout": "karmart_vulkan_prism",
    "clay_headlight": "karmart_clay_ao",
}


def _apply_button_icon(
    btn: QtWidgets.QAbstractButton,
    icon_name: str,
    px: int = 16,
) -> None:
    """Attach a crisp SVG icon from ``karma_rt.ui.icons`` to any panel button."""
    icon = load_qicon(icon_name)
    if not icon.isNull():
        btn.setIcon(icon)
        btn.setIconSize(QtCore.QSize(px, px))

_STATE_LABELS: dict[str, tuple[str, str]] = {
    "UNINITIALIZED": ("OFF", "off"),
    "PREFLIGHT_CHECKING": ("CHECKING", "active"),
    "UNAVAILABLE": ("UNAVAILABLE", "degraded"),
    "READY_OFF": ("OFF", "off"),
    "PREVIEW_DIFF": ("PREVIEW", "active"),
    "APPLYING_OVERRIDE": ("APPLYING", "active"),
    "ACTIVE_IDLE": ("ACTIVE", "active"),
    "ACTIVE_TURBO_INTERACT": ("TURBO", "turbo"),
    "ACTIVE_PAUSED": ("PAUSED", "paused"),
    "ACTIVE_DISK_RENDER_YIELD": ("DISK YIELD", "yield"),
    "RESTORING": ("RESTORING", "active"),
    "EXTERNAL_TAKEOVER": ("EXTERNAL", "paused"),
    "DEGRADED": ("DEGRADED", "degraded"),
}

_PANEL_STYLESHEET = """
QWidget#KarmaRTPanelWidget {
    background-color: #232323;
    color: #e6e6e6;
    font-family: "Segoe UI", "Helvetica Neue", sans-serif;
    font-size: 12px;
}
QScrollArea#panelScrollArea, QWidget#panelScrollContent {
    background-color: #232323;
    border: none;
}
QFrame#hudCard, QFrame#tierCard, QFrame#drawerBody {
    background-color: #2c2c2c;
    border: 1px solid #3f3f3f;
    border-radius: 5px;
}
QLabel#panelTitle {
    color: #f4f4f5;
    font-size: 14px;
    font-weight: 700;
}
QLabel#metaLabel, QLabel#subtleLabel {
    color: #a1a1aa;
    font-size: 11px;
}
QLabel#sectionHeader {
    color: #d4d4d8;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.4px;
}
QLabel#statusPill {
    border-radius: 10px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
    border: 1px solid #52525b;
    background-color: #333338;
    color: #e4e4e7;
}
QLabel#statusPill[pillTone="active"] {
    background-color: #123347;
    border: 1px solid #38bdf8;
    color: #bae6fd;
}
QLabel#statusPill[pillTone="turbo"] {
    background-color: #103b4a;
    border: 1px solid #22d3ee;
    color: #a5f3fc;
}
QLabel#statusPill[pillTone="vulkan"] {
    background-color: #2c1e4a;
    border: 1px solid #a78bfa;
    color: #ede9fe;
}
QLabel#statusPill[pillTone="paused"] {
    background-color: #422b08;
    border: 1px solid #f59e0b;
    color: #fde68a;
}
QLabel#statusPill[pillTone="yield"] {
    background-color: #45260b;
    border: 1px solid #fb923c;
    color: #fed7aa;
}
QLabel#statusPill[pillTone="degraded"] {
    background-color: #4a151b;
    border: 1px solid #ef4444;
    color: #fecaca;
}
QLabel#statusPill[pillTone="off"] {
    background-color: #323236;
    border: 1px solid #52525b;
    color: #d4d4d8;
}
QLabel#overrideBadge {
    background-color: #103a28;
    border: 1px solid #22c55e;
    border-radius: 4px;
    color: #86efac;
    font-size: 11px;
    font-weight: 700;
    padding: 5px 8px;
}
QLabel#overrideBadge[safetyTone="warn"] {
    background-color: #422b08;
    border: 1px solid #f59e0b;
    color: #fde68a;
}
QLabel#gpuBadge {
    background-color: #252830;
    border: 1px solid #3f4654;
    border-radius: 4px;
    color: #cbd5e1;
    font-size: 11px;
    font-weight: 600;
    padding: 4px 8px;
}
QLabel#gpuBadge[vramTone="ok"] {
    background-color: #162b26;
    border: 1px solid #2dd4bf;
    color: #99f6e4;
}
QLabel#gpuBadge[vramTone="warn"] {
    background-color: #422b08;
    border: 1px solid #f59e0b;
    color: #fde68a;
}
QLabel#gpuBadge[vramTone="critical"] {
    background-color: #4a151b;
    border: 1px solid #ef4444;
    color: #fecaca;
}
QPushButton[miniToggle="true"] {
    padding: 4px 6px;
    font-size: 11px;
    font-weight: 600;
}
QPushButton[miniToggle="true"]:checked {
    background-color: #15425c;
    border: 1px solid #38bdf8;
    color: #e0f2fe;
}
QFrame#cameraLockBar {
    background-color: #422b08;
    border: 1px solid #f59e0b;
    border-radius: 4px;
}
QLabel#cameraLockLabel {
    color: #fde68a;
    font-size: 11px;
    font-weight: 700;
}
QPushButton#unlockOrbitBtn {
    background-color: #b45309;
    border: 1px solid #fbbf24;
    border-radius: 4px;
    color: #fffbeb;
    font-size: 11px;
    font-weight: 700;
    padding: 3px 9px;
}
QPushButton#unlockOrbitBtn:hover {
    background-color: #d97706;
}
QPushButton#heroRtBtn {
    min-height: 40px;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 800;
    padding: 6px 12px;
    text-align: center;
}
QPushButton#heroRtBtn[heroState="off"] {
    background-color: #164e39;
    border: 1px solid #22c55e;
    color: #dcfce7;
}
QPushButton#heroRtBtn[heroState="off"]:hover {
    background-color: #1b6147;
}
QPushButton#heroRtBtn[heroState="on"] {
    background-color: #15425c;
    border: 2px solid #38bdf8;
    color: #e0f2fe;
}
QPushButton#heroRtBtn[heroState="on"]:hover {
    background-color: #1a5475;
}
QPushButton#heroRtBtn[heroState="degraded"] {
    background-color: #422b08;
    border: 1px solid #f59e0b;
    color: #fde68a;
}
QFrame#materialsAlertBar {
    background-color: #422b08;
    border: 1px solid #f59e0b;
    border-radius: 4px;
}
QLabel#materialsAlertLabel {
    color: #fde68a;
    font-size: 11px;
    font-weight: 700;
}
QPushButton#showMaterialsBtn {
    background-color: #b45309;
    border: 1px solid #fbbf24;
    border-radius: 4px;
    color: #fffbeb;
    font-size: 11px;
    font-weight: 700;
    padding: 4px 10px;
}
QPushButton#showMaterialsBtn:hover {
    background-color: #d97706;
}
QFrame#activeTweaksBar {
    background-color: #162d3d;
    border: 1px solid #0ea5e9;
    border-radius: 4px;
}
QLabel#activeTweaksLabel {
    color: #bae6fd;
    font-size: 11px;
    font-weight: 600;
}
QPushButton#resetTweaksBtn {
    background-color: #0369a1;
    border: 1px solid #38bdf8;
    border-radius: 4px;
    color: #f0f9ff;
    font-size: 11px;
    font-weight: 700;
    padding: 3px 9px;
}
QPushButton#resetTweaksBtn:hover {
    background-color: #0284c7;
}
QLabel#feedbackLabel {
    background-color: #26262a;
    border: 1px solid #3f3f46;
    border-radius: 4px;
    color: #d4d4d8;
    font-size: 11px;
    padding: 4px 8px;
}
QLabel#feedbackLabel[feedbackTone="error"] {
    background-color: #451419;
    border: 1px solid #ef4444;
    color: #fecaca;
}
QLabel#feedbackLabel[feedbackTone="warn"] {
    background-color: #422b08;
    border: 1px solid #f59e0b;
    color: #fde68a;
}
QLabel#feedbackLabel[feedbackTone="ok"] {
    background-color: #103a28;
    border: 1px solid #22c55e;
    color: #bbf7d0;
}
QPushButton {
    background-color: #38383d;
    border: 1px solid #52525b;
    border-radius: 4px;
    color: #f4f4f5;
    padding: 5px 6px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #44444b;
    border-color: #71717a;
}
QPushButton:pressed {
    background-color: #2f2f34;
}
QPushButton:disabled {
    background-color: #2b2b2f;
    border-color: #3a3a40;
    color: #71717a;
}
QPushButton[presetButton="true"] {
    min-height: 36px;
    font-size: 12px;
    text-align: center;
}
QPushButton[presetButton="true"]:checked {
    background-color: #15425c;
    border: 1px solid #38bdf8;
    color: #e0f2fe;
}
QPushButton#restoreBtn {
    background-color: #164e39;
    border: 1px solid #22c55e;
    color: #dcfce7;
    font-size: 11px;
    font-weight: 700;
    padding: 5px 5px;
}
QPushButton#restoreBtn:hover {
    background-color: #1b6147;
}
QPushButton#emergencyResetBtn {
    background-color: #5b1820;
    border: 1px solid #ef4444;
    color: #fee2e2;
    font-size: 11px;
    font-weight: 700;
    padding: 5px 5px;
}
QPushButton#emergencyResetBtn:hover {
    background-color: #781f29;
}
QPushButton#applyVerifiedBtn {
    background-color: #15425c;
    border: 1px solid #38bdf8;
    color: #e0f2fe;
    font-weight: 700;
}
QPushButton#applyVerifiedBtn:hover {
    background-color: #1a5475;
}
QPushButton#drawerToggle {
    background-color: #303035;
    border: 1px solid #45454c;
    border-radius: 4px;
    color: #e4e4e7;
    font-weight: 700;
    padding: 6px 10px;
    text-align: left;
}
QPushButton#drawerToggle:hover {
    background-color: #3a3a40;
}
QComboBox {
    background-color: #333338;
    border: 1px solid #52525b;
    border-radius: 4px;
    color: #f4f4f5;
    font-size: 12px;
    padding: 3px 7px;
}
QComboBox QAbstractItemView {
    background-color: #2b2b30;
    color: #f4f4f5;
    font-size: 12px;
    selection-background-color: #15425c;
}
QCheckBox {
    color: #e4e4e7;
    font-size: 12px;
    spacing: 6px;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
}
QTableWidget {
    background-color: #222226;
    alternate-background-color: #28282d;
    border: 1px solid #3f3f46;
    color: #e4e4e7;
    gridline-color: #38383f;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 11px;
}
QHeaderView::section {
    background-color: #303036;
    color: #d4d4d8;
    border: 1px solid #3f3f46;
    padding: 4px 6px;
    font-weight: 700;
    font-size: 11px;
}
QListWidget, QPlainTextEdit {
    background-color: #202024;
    border: 1px solid #3f3f46;
    border-radius: 4px;
    color: #e4e4e7;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 11px;
}
"""


def _repolish(widget: QtWidgets.QWidget) -> None:
    style = widget.style()
    if style is not None:
        style.unpolish(widget)
        style.polish(widget)


def _set_dynamic_prop(widget: QtWidgets.QWidget, name: str, value: Any) -> bool:
    """Update a Qt dynamic property and repolish ONLY when the value actually changed."""
    if widget.property(name) == value:
        return False
    widget.setProperty(name, value)
    _repolish(widget)
    return True


def _configure_compact_combo(combo: QtWidgets.QComboBox, min_chars: int = 6) -> None:
    """Configure a narrow-dock-safe QComboBox that ignores long item text widths."""
    combo.setMinimumContentsLength(min_chars)
    combo.setSizePolicy(
        QtWidgets.QSizePolicy.Policy.Ignored,
        QtWidgets.QSizePolicy.Policy.Fixed,
    )
    combo.setSizeAdjustPolicy(
        QtWidgets.QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
    )


def _extract_viewer_name(viewer: Any) -> str:
    if viewer is None:
        return ""
    if isinstance(viewer, str):
        return viewer.strip()
    name_attr = getattr(viewer, "name", None)
    if callable(name_attr):
        try:
            return str(name_attr()).strip()
        except Exception:
            return ""
    if isinstance(name_attr, str):
        return name_attr.strip()
    return str(viewer).strip()


def _format_diff_value(value: Any) -> tuple[str, str]:
    """Return ``(compact_display, full_tooltip)`` for a USD attribute value."""
    if value is None:
        return "—", "<unset / default>"
    raw = str(value)
    if isinstance(value, str) and value.startswith("[") and value.endswith("]"):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, list) and parsed:
                # pixeloracle: ["variance", {...}]
                if isinstance(parsed[0], str) and len(parsed) >= 2 and isinstance(parsed[1], dict):
                    cfg = parsed[1]
                    mode = parsed[0]
                    var = cfg.get("variance")
                    minr = cfg.get("minrays")
                    return f"{mode}(min={minr}, var={var})", raw
                # imagefilter: [["denoise", {"engine": "optix", ...}]]
                if isinstance(parsed[0], list) and len(parsed[0]) >= 2 and isinstance(parsed[0][1], dict):
                    flt_name = parsed[0][0]
                    cfg = parsed[0][1]
                    eng = cfg.get("engine", "")
                    aovs = ",".join(str(x) for x in (cfg.get("aovs") or ()))
                    return f"{flt_name}:{eng}({aovs})", raw
        except Exception:
            pass
    if len(raw) > 34:
        return f"{raw[:31]}...", raw
    return raw, raw


class _CollapsibleDrawer(QtWidgets.QWidget):
    """Lightweight progressive-disclosure drawer (collapsed by default)."""

    toggled = QtCore.Signal(bool)

    def __init__(
        self,
        title: str,
        *,
        expanded: bool = False,
        parent: QtWidgets.QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._title = title
        self._badge = ""

        outer = QtWidgets.QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(4)

        self.toggle_button = QtWidgets.QPushButton(self)
        self.toggle_button.setObjectName("drawerToggle")
        self.toggle_button.setMinimumWidth(0)
        self.toggle_button.setCheckable(True)
        self.toggle_button.setChecked(expanded)
        self.toggle_button.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.toggle_button.toggled.connect(self._handle_toggled)
        outer.addWidget(self.toggle_button)

        self.body = QtWidgets.QFrame(self)
        self.body.setObjectName("drawerBody")
        self.body.setVisible(expanded)
        self.content_layout = QtWidgets.QVBoxLayout(self.body)
        self.content_layout.setContentsMargins(10, 10, 10, 10)
        self.content_layout.setSpacing(8)
        outer.addWidget(self.body)

        self._update_title()

    def _update_title(self) -> None:
        arrow = "▼" if self.toggle_button.isChecked() else "▶"
        suffix = f"  [{self._badge}]" if self._badge else ""
        self.toggle_button.setText(f"{arrow}  {self._title}{suffix}")

    def _handle_toggled(self, checked: bool) -> None:
        self.body.setVisible(checked)
        self._update_title()
        self.toggled.emit(checked)

    def is_expanded(self) -> bool:
        return bool(self.toggle_button.isChecked())

    def set_expanded(self, expanded: bool) -> None:
        self.toggle_button.setChecked(bool(expanded))

    def set_badge(self, text: str) -> None:
        self._badge = text.strip()
        self._update_title()


class KarmaRTPanelWidget(QtWidgets.QWidget):
    """Progressive-disclosure PySide6 Python Panel for Houdini 22 KarmaRT."""

    def __init__(
        self,
        controller: Any = None,
        parent: QtWidgets.QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("KarmaRTPanelWidget")
        self.setWindowTitle("Karma RT")
        self.setMinimumWidth(345)
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Expanding,
        )
        self.setStyleSheet(_PANEL_STYLESHEET)

        self._controller: Any = (
            controller if controller is not None else _get_default_controller()
        )
        self._snapshot: Any | None = None
        self._last_preview: Any | None = None
        self._preset_specs = get_presets()
        self._auto_turbo_enabled: bool = False
        self._ticking_auto_turbo: bool = False
        self._cleaned_up: bool = False
        self._listener_registered: bool = False

        # Non-blocking Auto-Turbo QTimer (runs ONLY when enabled AND visible).
        poll_ms = 60
        auto_turbo_obj = getattr(self._controller, "auto_turbo", None)
        cfg = getattr(auto_turbo_obj, "config", None)
        cfg_poll = getattr(cfg, "poll_interval_ms", None)
        if isinstance(cfg_poll, int) and cfg_poll > 0:
            poll_ms = cfg_poll
        self._auto_turbo_timer = QtCore.QTimer(self)
        self._auto_turbo_timer.setSingleShot(False)
        self._auto_turbo_timer.setInterval(poll_ms)
        self._auto_turbo_timer.timeout.connect(self._on_auto_turbo_tick)

        self._build_ui()
        self._register_listener()

        # Guard cleanup if Qt destroys the C++ object directly.
        controller_ref = self._controller
        listener_ref = self._on_controller_snapshot
        timer_ref = self._auto_turbo_timer

        def _on_destroyed(_obj: Any = None) -> None:
            try:
                timer_ref.stop()
            except Exception:
                pass
            try:
                controller_ref.remove_listener(listener_ref)
            except Exception:
                pass

        self.destroyed.connect(_on_destroyed)

        self.refresh_viewers()
        self.refresh_state()

    @property
    def controller(self) -> Any:
        return self._controller

    @property
    def snapshot(self) -> Any | None:
        return self._snapshot

    @property
    def auto_turbo_timer(self) -> QtCore.QTimer:
        return self._auto_turbo_timer

    def sizeHint(self) -> QtCore.QSize:
        return QtCore.QSize(400, 760)

    def _register_listener(self) -> None:
        add_fn = getattr(self._controller, "add_listener", None)
        if callable(add_fn) and not self._listener_registered:
            try:
                add_fn(self._on_controller_snapshot)
                self._listener_registered = True
            except Exception:
                self._listener_registered = False

    def _build_ui(self) -> None:
        root_layout = QtWidgets.QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        scroll = QtWidgets.QScrollArea(self)
        scroll.setObjectName("panelScrollArea")
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        root_layout.addWidget(scroll)

        content = QtWidgets.QWidget(scroll)
        content.setObjectName("panelScrollContent")
        content.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Preferred,
        )
        scroll.setWidget(content)

        main_layout = QtWidgets.QVBoxLayout(content)
        main_layout.setContentsMargins(6, 6, 6, 8)
        main_layout.setSpacing(8)

        # ------------------------------------------------------------------
        # Top Truthful Status Strip (Mini-HUD)
        # ------------------------------------------------------------------
        hud_card = QtWidgets.QFrame(content)
        hud_card.setObjectName("hudCard")
        hud_layout = QtWidgets.QVBoxLayout(hud_card)
        hud_layout.setContentsMargins(8, 8, 8, 8)
        hud_layout.setSpacing(6)

        header_row = QtWidgets.QHBoxLayout()
        header_row.setSpacing(6)
        title_icon_lbl = QtWidgets.QLabel(hud_card)
        title_icon = load_qicon("karmart_rt_power")
        if not title_icon.isNull():
            title_icon_lbl.setPixmap(title_icon.pixmap(18, 18))
        header_row.addWidget(title_icon_lbl, 0)
        title_lbl = QtWidgets.QLabel("Karma RT v3.1", hud_card)
        title_lbl.setObjectName("panelTitle")
        header_row.addWidget(title_lbl, 0)
        header_row.addStretch(1)

        self.status_pill = QtWidgets.QLabel("OFF", hud_card)
        self.status_pill.setObjectName("statusPill")
        self.status_pill.setProperty("pillTone", "off")
        self.status_pill.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        header_row.addWidget(self.status_pill, 0)
        hud_layout.addLayout(header_row)

        gpu_row = QtWidgets.QHBoxLayout()
        gpu_row.setSpacing(6)
        self.gpu_badge = QtWidgets.QLabel("GPU: Probing...", hud_card)
        self.gpu_badge.setObjectName("gpuBadge")
        self.gpu_badge.setProperty("vramTone", "neutral")
        self.gpu_badge.setWordWrap(True)
        gpu_row.addWidget(self.gpu_badge, 1)

        self.warm_optix_btn = QtWidgets.QPushButton("OptiX", hud_card)
        self.warm_optix_btn.setObjectName("warmOptixBtn")
        self.warm_optix_btn.setProperty("miniToggle", True)
        self.warm_optix_btn.setMinimumWidth(0)
        _apply_button_icon(self.warm_optix_btn, "karmart_optix_warm", 14)
        self.warm_optix_btn.setToolTip(
            "Launch Houdini 22 Karma XPU Kernel Pre-Compiler (karma_precompile_xpu) to eliminate cold-start stalls."
        )
        self.warm_optix_btn.clicked.connect(self._on_warm_optix_clicked)
        self.warm_optix_btn.setVisible(False)
        gpu_row.addWidget(self.warm_optix_btn, 0)
        hud_layout.addLayout(gpu_row)

        self.meta_label = QtWidgets.QLabel("LOP: — · Settings: — · Denoiser: UNKNOWN", hud_card)
        self.meta_label.setObjectName("metaLabel")
        self.meta_label.setWordWrap(True)
        hud_layout.addWidget(self.meta_label)

        # Emerald safety badge (visible strictly when override_active is True)
        self.override_badge = QtWidgets.QLabel(
            "VIEWPORT OVERRIDE ACTIVE · FINAL RENDER UNTOUCHED",
            hud_card,
        )
        self.override_badge.setObjectName("overrideBadge")
        self.override_badge.setProperty("safetyTone", "ok")
        self.override_badge.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.override_badge.setWordWrap(True)
        self.override_badge.setVisible(False)
        hud_layout.addWidget(self.override_badge)

        # Amber Camera Lock warning bar (visible strictly when camera_locked is True)
        self.camera_lock_bar = QtWidgets.QFrame(hud_card)
        self.camera_lock_bar.setObjectName("cameraLockBar")
        cam_row = QtWidgets.QHBoxLayout(self.camera_lock_bar)
        cam_row.setContentsMargins(8, 5, 8, 5)
        cam_row.setSpacing(8)
        self.camera_lock_label = QtWidgets.QLabel("CAM LOCKED:", self.camera_lock_bar)
        self.camera_lock_label.setObjectName("cameraLockLabel")
        self.camera_lock_label.setWordWrap(True)
        cam_row.addWidget(self.camera_lock_label, 1)

        self.unlock_orbit_btn = QtWidgets.QPushButton("Unlock Orbit", self.camera_lock_bar)
        self.unlock_orbit_btn.setObjectName("unlockOrbitBtn")
        _apply_button_icon(self.unlock_orbit_btn, "karmart_overlays", 14)
        self.unlock_orbit_btn.setToolTip(
            "Unlock camera and switch viewport to an interactive orbit copy."
        )
        self.unlock_orbit_btn.clicked.connect(self._on_unlock_orbit_clicked)
        cam_row.addWidget(self.unlock_orbit_btn, 0)
        self.camera_lock_bar.setVisible(False)
        hud_layout.addWidget(self.camera_lock_bar)

        # Viewer selector row
        viewer_row = QtWidgets.QHBoxLayout()
        viewer_row.setSpacing(6)
        viewer_lbl = QtWidgets.QLabel("Viewer:", hud_card)
        viewer_lbl.setObjectName("subtleLabel")
        viewer_row.addWidget(viewer_lbl)

        self.viewer_combo = QtWidgets.QComboBox(hud_card)
        _configure_compact_combo(self.viewer_combo, min_chars=6)
        self.viewer_combo.currentIndexChanged.connect(self._on_viewer_changed)
        viewer_row.addWidget(self.viewer_combo, 1)

        self.refresh_btn = QtWidgets.QPushButton("Refresh", hud_card)
        self.refresh_btn.setMinimumWidth(0)
        _apply_button_icon(self.refresh_btn, "karmart_restore", 14)
        self.refresh_btn.setToolTip("Refresh Solaris Scene Viewer list and observed render state.")
        self.refresh_btn.clicked.connect(self._on_refresh_clicked)
        viewer_row.addWidget(self.refresh_btn, 0)
        hud_layout.addLayout(viewer_row)

        # RenderPass selector row (visible automatically when stage defines RenderPasses)
        self.render_pass_row_widget = QtWidgets.QWidget(hud_card)
        pass_row = QtWidgets.QHBoxLayout(self.render_pass_row_widget)
        pass_row.setContentsMargins(0, 0, 0, 0)
        pass_row.setSpacing(6)
        pass_lbl = QtWidgets.QLabel("Pass:", self.render_pass_row_widget)
        pass_lbl.setObjectName("subtleLabel")
        pass_row.addWidget(pass_lbl, 0)
        self.render_pass_combo = QtWidgets.QComboBox(self.render_pass_row_widget)
        _configure_compact_combo(self.render_pass_combo, min_chars=8)
        self.render_pass_combo.setToolTip(
            "Select active Solaris RenderPass and re-bind KarmaRT LOP:Custom overrides to its RenderSettings."
        )
        self.render_pass_combo.currentIndexChanged.connect(self._on_render_pass_changed)
        pass_row.addWidget(self.render_pass_combo, 1)
        self.render_pass_row_widget.setVisible(False)
        hud_layout.addWidget(self.render_pass_row_widget)

        self.feedback_label = QtWidgets.QLabel("", hud_card)
        self.feedback_label.setObjectName("feedbackLabel")
        self.feedback_label.setProperty("feedbackTone", "info")
        self.feedback_label.setWordWrap(True)
        self.feedback_label.setVisible(False)
        hud_layout.addWidget(self.feedback_label)

        main_layout.addWidget(hud_card)

        # ------------------------------------------------------------------
        # Tier 0 — ADHD-Friendly Primary Surface
        # ------------------------------------------------------------------
        tier0_card = QtWidgets.QFrame(content)
        tier0_card.setObjectName("tierCard")
        tier0_layout = QtWidgets.QVBoxLayout(tier0_card)
        tier0_layout.setContentsMargins(8, 8, 8, 8)
        tier0_layout.setSpacing(8)

        # Hero 1-Click RT Toggle (always visible first, clear ON/OFF state)
        self.hero_rt_btn = QtWidgets.QPushButton(
            "Enable RT · Karma XPU",
            tier0_card,
        )
        self.hero_rt_btn.setObjectName("heroRtBtn")
        self.hero_rt_btn.setProperty("heroState", "off")
        self.hero_rt_btn.setMinimumWidth(0)
        self.hero_rt_btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        _apply_button_icon(self.hero_rt_btn, "karmart_rt_power", 20)
        self.hero_rt_btn.setToolTip(
            "One-click toggle for Interactive Lookdev on the selected Karma engine with Viewport Materials & Render Purpose guaranteed ON."
        )
        self.hero_rt_btn.clicked.connect(self._on_hero_rt_clicked)
        tier0_layout.addWidget(self.hero_rt_btn)

        # Engine selector (live-switches Karma XPU <-> Karma CPU when active)
        engine_row = QtWidgets.QHBoxLayout()
        engine_row.setSpacing(6)
        engine_lbl = QtWidgets.QLabel("Engine:", tier0_card)
        engine_lbl.setObjectName("subtleLabel")
        engine_row.addWidget(engine_lbl, 0)

        self.engine_combo = QtWidgets.QComboBox(tier0_card)
        _configure_compact_combo(self.engine_combo, min_chars=8)
        self.engine_combo.addItem("Karma XPU", "Karma XPU")
        self.engine_combo.addItem("Karma CPU", "Karma CPU")
        self.engine_combo.setToolTip(
            "Preferred Karma Hydra delegate (switching while active immediately updates RT with materials shown)."
        )
        self.engine_combo.currentIndexChanged.connect(self._on_engine_changed)
        engine_row.addWidget(self.engine_combo, 1)
        tier0_layout.addLayout(engine_row)

        # Auto-appearing Amber Alert Bar whenever materials/render-purpose are suppressed
        self.materials_alert_bar = QtWidgets.QFrame(tier0_card)
        self.materials_alert_bar.setObjectName("materialsAlertBar")
        mat_row = QtWidgets.QHBoxLayout(self.materials_alert_bar)
        mat_row.setContentsMargins(8, 5, 8, 5)
        mat_row.setSpacing(8)
        self.materials_alert_label = QtWidgets.QLabel(
            "Materials suppressed in viewport.",
            self.materials_alert_bar,
        )
        self.materials_alert_label.setObjectName("materialsAlertLabel")
        self.materials_alert_label.setWordWrap(True)
        mat_row.addWidget(self.materials_alert_label, 1)

        self.show_materials_btn = QtWidgets.QPushButton(
            "Show Materials",
            self.materials_alert_bar,
        )
        self.show_materials_btn.setObjectName("showMaterialsBtn")
        self.show_materials_btn.setMinimumWidth(0)
        _apply_button_icon(self.show_materials_btn, "karmart_materials_on", 14)
        self.show_materials_btn.setToolTip(
            "Force Viewport Materials, Render Purpose, Smooth Shading, and Scene Lights ON."
        )
        self.show_materials_btn.clicked.connect(self._on_show_materials_clicked)
        mat_row.addWidget(self.show_materials_btn, 0)
        self.materials_alert_bar.setVisible(False)
        tier0_layout.addWidget(self.materials_alert_bar)

        # Auto-appearing Working-Memory Active Tweaks Strip
        self.active_tweaks_bar = QtWidgets.QFrame(tier0_card)
        self.active_tweaks_bar.setObjectName("activeTweaksBar")
        tw_row = QtWidgets.QHBoxLayout(self.active_tweaks_bar)
        tw_row.setContentsMargins(8, 5, 8, 5)
        tw_row.setSpacing(8)
        self.active_tweaks_label = QtWidgets.QLabel(
            "Active Tweaks: None",
            self.active_tweaks_bar,
        )
        self.active_tweaks_label.setObjectName("activeTweaksLabel")
        self.active_tweaks_label.setWordWrap(True)
        tw_row.addWidget(self.active_tweaks_label, 1)

        self.reset_tweaks_btn = QtWidgets.QPushButton(
            "Clear Tweaks",
            self.active_tweaks_bar,
        )
        self.reset_tweaks_btn.setObjectName("resetTweaksBtn")
        self.reset_tweaks_btn.setMinimumWidth(0)
        _apply_button_icon(self.reset_tweaks_btn, "karmart_reset", 14)
        self.reset_tweaks_btn.setToolTip(
            "Reset temporary viewport tweaks (crop, lighting override, proxy, freeze, solo, clamps) without leaving RT."
        )
        self.reset_tweaks_btn.clicked.connect(self._on_reset_tweaks_clicked)
        tw_row.addWidget(self.reset_tweaks_btn, 0)
        self.active_tweaks_bar.setVisible(False)
        tier0_layout.addWidget(self.active_tweaks_bar)

        presets_header = QtWidgets.QLabel("LOOKDEV PRESETS (ZERO-RESTART)", tier0_card)
        presets_header.setObjectName("sectionHeader")
        tier0_layout.addWidget(presets_header)

        preset_grid = QtWidgets.QGridLayout()
        preset_grid.setSpacing(6)
        self.preset_buttons: dict[str, QtWidgets.QPushButton] = {}
        for idx, (preset_id, label, _default_delegate) in enumerate(_PRESET_BUTTON_SPECS):
            btn = QtWidgets.QPushButton(label, tier0_card)
            btn.setCheckable(True)
            btn.setProperty("presetButton", True)
            btn.setMinimumWidth(0)
            _apply_button_icon(btn, _PRESET_ICON_NAMES.get(preset_id, "karmart_lookdev"), 18)
            spec = self._preset_specs.get(preset_id)
            if spec is not None:
                btn.setToolTip(spec.description)
            btn.clicked.connect(
                lambda _checked=False, pid=preset_id: self._on_preset_clicked(pid)
            )
            self.preset_buttons[preset_id] = btn
            if preset_id == "clay_headlight":
                btn.setMinimumHeight(30)
                preset_grid.addWidget(btn, 2, 0, 1, 2)
            else:
                preset_grid.addWidget(btn, idx // 2, idx % 2)
        tier0_layout.addLayout(preset_grid)

        self.auto_turbo_checkbox = QtWidgets.QCheckBox(
            "Auto-Turbo on Tumble/Edit", tier0_card
        )
        self.auto_turbo_checkbox.setToolTip(
            "Temporarily lowers IPR proxy resolution and sample percentage during camera motion or edits."
        )
        self.auto_turbo_checkbox.toggled.connect(self._on_auto_turbo_toggled)
        tier0_layout.addWidget(self.auto_turbo_checkbox)

        toggles_row = QtWidgets.QHBoxLayout()
        toggles_row.setSpacing(10)
        self.clean_overlays_checkbox = QtWidgets.QCheckBox(
            "Clean Overlays", tier0_card
        )
        self.clean_overlays_checkbox.setToolTip(
            "Hide viewport guides, HUD clutter, and H22.0.429 reference grid during lookdev."
        )
        self.clean_overlays_checkbox.toggled.connect(self._on_clean_overlays_toggled)
        toggles_row.addWidget(self.clean_overlays_checkbox)

        self.render_stats_checkbox = QtWidgets.QCheckBox(
            "Karma Stats HUD", tier0_card
        )
        self.render_stats_checkbox.setToolTip(
            "Toggle Houdini's native Karma render statistics viewport overlay."
        )
        self.render_stats_checkbox.toggled.connect(self._on_render_stats_toggled)
        toggles_row.addWidget(self.render_stats_checkbox)
        tier0_layout.addLayout(toggles_row)

        # Progressive Disclosure Drawer for Stage Boosters & Shading Tweaks
        self.boosters_drawer = _CollapsibleDrawer(
            "Stage Boosters && Tweaks",
            expanded=False,
            parent=tier0_card,
        )
        bd = self.boosters_drawer.content_layout

        # Speed Multipliers (Focus Crop & Session Resolution Scale — zero-restart)
        speed_row = QtWidgets.QHBoxLayout()
        speed_row.setSpacing(6)

        crop_lbl = QtWidgets.QLabel("Crop:", self.boosters_drawer.body)
        crop_lbl.setObjectName("subtleLabel")
        speed_row.addWidget(crop_lbl, 0)

        self.focus_crop_combo = QtWidgets.QComboBox(self.boosters_drawer.body)
        _configure_compact_combo(self.focus_crop_combo, min_chars=8)
        for crop_key, (crop_label, _ndc) in FOCUS_CROP_REGIONS.items():
            self.focus_crop_combo.addItem(crop_label, crop_key)
        self.focus_crop_combo.setToolTip(
            "Zero-restart dataWindowNDC Focus Crop (Center 50% = 4x fewer pixels, Center 33% = 9x fewer)."
        )
        self.focus_crop_combo.currentIndexChanged.connect(self._on_focus_crop_changed)
        speed_row.addWidget(self.focus_crop_combo, 1)

        scale_lbl = QtWidgets.QLabel("Res:", self.boosters_drawer.body)
        scale_lbl.setObjectName("subtleLabel")
        speed_row.addWidget(scale_lbl, 0)

        self.res_scale_combo = QtWidgets.QComboBox(self.boosters_drawer.body)
        for scale_val in SUPPORTED_RESOLUTION_SCALES:
            pct = int(round(scale_val * 100))
            self.res_scale_combo.addItem(f"{pct}%", float(scale_val))
        self.res_scale_combo.setToolTip(
            "Zero-restart viewport resolution multiplier on LOP:Custom (production resolution untouched)."
        )
        self.res_scale_combo.currentIndexChanged.connect(self._on_res_scale_changed)
        speed_row.addWidget(self.res_scale_combo, 0)
        bd.addLayout(speed_row)

        # Dedicated Full-Width Lighting Diagnostic row (prevents "Scene Ligh..." truncation)
        light_row = QtWidgets.QHBoxLayout()
        light_row.setSpacing(6)

        light_lbl = QtWidgets.QLabel("Light:", self.boosters_drawer.body)
        light_lbl.setObjectName("subtleLabel")
        light_row.addWidget(light_lbl, 0)

        self.lighting_mode_combo = QtWidgets.QComboBox(self.boosters_drawer.body)
        _configure_compact_combo(self.lighting_mode_combo, min_chars=10)
        for mode_key, (mode_label, _ov) in LIGHTING_DIAGNOSTIC_MODES.items():
            self.lighting_mode_combo.addItem(mode_label, mode_key)
        self.lighting_mode_combo.setToolTip(
            "Zero-restart Lookdev Lighting Diagnostic Mode (Scene, Headlight AO, Studio Dome, Emissive Only, Unlit Albedo)."
        )
        self.lighting_mode_combo.currentIndexChanged.connect(self._on_lighting_mode_changed)
        light_row.addWidget(self.lighting_mode_combo, 1)
        bd.addLayout(light_row)

        # Purpose / Ray-Budget Modifiers Row
        modifier_row = QtWidgets.QHBoxLayout()
        modifier_row.setSpacing(6)

        self.purpose_btn = QtWidgets.QPushButton("Proxy Geo", self.boosters_drawer.body)
        self.purpose_btn.setCheckable(True)
        self.purpose_btn.setProperty("miniToggle", True)
        self.purpose_btn.setMinimumWidth(0)
        _apply_button_icon(self.purpose_btn, "karmart_proxy_cube", 14)
        self.purpose_btn.setToolTip(
            "Switch Hydra includedPurposes between Render and Proxy geometry (zero-restart)."
        )
        self.purpose_btn.clicked.connect(self._on_purpose_btn_clicked)
        modifier_row.addWidget(self.purpose_btn, 1)

        self.ray_clamp_btn = QtWidgets.QPushButton("Ray Clamp", self.boosters_drawer.body)
        self.ray_clamp_btn.setCheckable(True)
        self.ray_clamp_btn.setProperty("miniToggle", True)
        self.ray_clamp_btn.setMinimumWidth(0)
        _apply_button_icon(self.ray_clamp_btn, "karmart_turbo", 14)
        self.ray_clamp_btn.setToolTip(
            "Opt-in Ray-Budget Clamp (diffuse=1, reflect=1, refract=2, vol=0). Triggers 1x Karma restart."
        )
        self.ray_clamp_btn.clicked.connect(self._on_ray_clamp_clicked)
        modifier_row.addWidget(self.ray_clamp_btn, 1)
        bd.addLayout(modifier_row)

        # Solaris Stage Acceleration Grid (4x2 layout — never clips in narrow docks)
        stage_grid = QtWidgets.QGridLayout()
        stage_grid.setSpacing(5)

        self.freeze_vp_btn = QtWidgets.QPushButton("Freeze", self.boosters_drawer.body)
        self.freeze_vp_btn.setCheckable(True)
        self.freeze_vp_btn.setProperty("miniToggle", True)
        self.freeze_vp_btn.setMinimumWidth(0)
        _apply_button_icon(self.freeze_vp_btn, "karmart_freeze", 14)
        self.freeze_vp_btn.setToolTip(
            "Freeze viewport USD updates (setSceneGraphStageLocked) while editing upstream LOPs."
        )
        self.freeze_vp_btn.clicked.connect(self._on_freeze_vp_clicked)
        stage_grid.addWidget(self.freeze_vp_btn, 0, 0)

        self.pin_stage_btn = QtWidgets.QPushButton("Pin", self.boosters_drawer.body)
        self.pin_stage_btn.setCheckable(True)
        self.pin_stage_btn.setProperty("miniToggle", True)
        self.pin_stage_btn.setMinimumWidth(0)
        _apply_button_icon(self.pin_stage_btn, "karmart_pin", 14)
        self.pin_stage_btn.setToolTip(
            "Pin stage to Display Flag (panesFollowCurrentNode=False) so selecting upstream LOPs never recomposes."
        )
        self.pin_stage_btn.clicked.connect(self._on_pin_stage_clicked)
        stage_grid.addWidget(self.pin_stage_btn, 0, 1)

        self.payload_btn = QtWidgets.QPushButton("Payloads", self.boosters_drawer.body)
        self.payload_btn.setCheckable(True)
        self.payload_btn.setProperty("miniToggle", True)
        self.payload_btn.setMinimumWidth(0)
        _apply_button_icon(self.payload_btn, "karmart_payload", 14)
        self.payload_btn.setToolTip(
            "Non-destructively isolate selected USD payloads via LopViewportLoadMasks (uncheck to restore all payloads)."
        )
        self.payload_btn.clicked.connect(self._on_payload_btn_clicked)
        stage_grid.addWidget(self.payload_btn, 1, 0)

        self.bbox_btn = QtWidgets.QPushButton("BBox", self.boosters_drawer.body)
        self.bbox_btn.setCheckable(True)
        self.bbox_btn.setProperty("miniToggle", True)
        self.bbox_btn.setMinimumWidth(0)
        _apply_button_icon(self.bbox_btn, "karmart_proxy_cube", 14)
        self.bbox_btn.setToolTip(
            "Switch selected Scene Graph prims to bounding-box drawMode proxy (click again to clear BBox proxies)."
        )
        self.bbox_btn.clicked.connect(self._on_bbox_btn_clicked)
        stage_grid.addWidget(self.bbox_btn, 1, 1)

        self.solo_geo_btn = QtWidgets.QPushButton("Solo G", self.boosters_drawer.body)
        self.solo_geo_btn.setProperty("miniToggle", True)
        self.solo_geo_btn.setMinimumWidth(0)
        _apply_button_icon(self.solo_geo_btn, "karmart_solo", 14)
        self.solo_geo_btn.setToolTip(
            "Non-destructively solo selected Scene Graph geometry (zero USD recomposition)."
        )
        self.solo_geo_btn.clicked.connect(self._on_solo_geo_clicked)
        stage_grid.addWidget(self.solo_geo_btn, 2, 0)

        self.solo_lights_btn = QtWidgets.QPushButton("Solo L", self.boosters_drawer.body)
        self.solo_lights_btn.setProperty("miniToggle", True)
        self.solo_lights_btn.setMinimumWidth(0)
        _apply_button_icon(self.solo_lights_btn, "karmart_light_mode", 14)
        self.solo_lights_btn.setToolTip(
            "Non-destructively solo selected Scene Graph lights."
        )
        self.solo_lights_btn.clicked.connect(self._on_solo_lights_clicked)
        stage_grid.addWidget(self.solo_lights_btn, 2, 1)

        self.unsolo_btn = QtWidgets.QPushButton("Unsolo", self.boosters_drawer.body)
        self.unsolo_btn.setProperty("miniToggle", True)
        self.unsolo_btn.setMinimumWidth(0)
        _apply_button_icon(self.unsolo_btn, "karmart_overlays", 14)
        self.unsolo_btn.setToolTip("Clear viewport Solo Geometry and Solo Lights overrides.")
        self.unsolo_btn.clicked.connect(self._on_unsolo_clicked)
        stage_grid.addWidget(self.unsolo_btn, 3, 0)

        self.gallery_btn = QtWidgets.QPushButton("Gallery", self.boosters_drawer.body)
        self.gallery_btn.setProperty("miniToggle", True)
        self.gallery_btn.setMinimumWidth(0)
        _apply_button_icon(self.gallery_btn, "karmart_gallery", 14)
        self.gallery_btn.setToolTip("Open Solaris Render Gallery tab.")
        self.gallery_btn.clicked.connect(self._on_gallery_clicked)
        stage_grid.addWidget(self.gallery_btn, 3, 1)

        bd.addLayout(stage_grid)
        tier0_layout.addWidget(self.boosters_drawer)

        # Direct Action Grid (2x2 ADHD-friendly layout — never clips in narrow docks)
        actions_header = QtWidgets.QLabel("SESSION CONTROLS", tier0_card)
        actions_header.setObjectName("sectionHeader")
        tier0_layout.addWidget(actions_header)

        direct_grid = QtWidgets.QGridLayout()
        direct_grid.setSpacing(6)

        self.pause_btn = QtWidgets.QPushButton("Pause", tier0_card)
        self.pause_btn.setMinimumWidth(0)
        _apply_button_icon(self.pause_btn, "karmart_pause", 15)
        self.pause_btn.setToolTip("Pause or resume interactive Hydra viewport rendering.")
        self.pause_btn.clicked.connect(self._on_pause_clicked)
        direct_grid.addWidget(self.pause_btn, 0, 0)

        self.snapshot_btn = QtWidgets.QPushButton("Snapshot", tier0_card)
        self.snapshot_btn.setMinimumWidth(0)
        _apply_button_icon(self.snapshot_btn, "karmart_snapshot", 15)
        self.snapshot_btn.setToolTip("Capture a quick Solaris viewport snapshot.")
        self.snapshot_btn.clicked.connect(self._on_snapshot_clicked)
        direct_grid.addWidget(self.snapshot_btn, 0, 1)

        self.ab_compare_btn = QtWidgets.QPushButton("A/B (0)", tier0_card)
        self.ab_compare_btn.setMinimumWidth(0)
        self.ab_compare_btn.setEnabled(False)
        _apply_button_icon(self.ab_compare_btn, "karmart_gallery", 15)
        self.ab_compare_btn.setToolTip("Open side-by-side / A-B Snapshot Comparator.")
        self.ab_compare_btn.clicked.connect(self._on_ab_compare_clicked)
        direct_grid.addWidget(self.ab_compare_btn, 1, 0)

        self.disk_yield_btn = QtWidgets.QPushButton("Disk Yield", tier0_card)
        self.disk_yield_btn.setMinimumWidth(0)
        _apply_button_icon(self.disk_yield_btn, "karmart_yield", 15)
        self.disk_yield_btn.setToolTip(
            "Pause/release interactive Karma GPU memory for disk renders and resume cleanly afterwards."
        )
        self.disk_yield_btn.clicked.connect(self._on_disk_yield_clicked)
        direct_grid.addWidget(self.disk_yield_btn, 1, 1)
        tier0_layout.addLayout(direct_grid)

        # Always-enabled high-contrast safety row
        safety_row = QtWidgets.QHBoxLayout()
        safety_row.setSpacing(6)

        self.restore_btn = QtWidgets.QPushButton("Restore Scene", tier0_card)
        self.restore_btn.setObjectName("restoreBtn")
        self.restore_btn.setMinimumWidth(0)
        self.restore_btn.setEnabled(True)
        _apply_button_icon(self.restore_btn, "karmart_restore", 14)
        self.restore_btn.setToolTip(
            "Remove Karma RT LOP:Custom overrides and restore the prior renderer cleanly."
        )
        self.restore_btn.clicked.connect(self._on_restore_clicked)
        safety_row.addWidget(self.restore_btn, 1)

        self.emergency_reset_btn = QtWidgets.QPushButton("Emergency Reset", tier0_card)
        self.emergency_reset_btn.setObjectName("emergencyResetBtn")
        self.emergency_reset_btn.setMinimumWidth(0)
        self.emergency_reset_btn.setEnabled(True)
        _apply_button_icon(self.emergency_reset_btn, "karmart_reset", 14)
        self.emergency_reset_btn.setToolTip(
            "Force-clear all Karma RT session overrides, overlays, Auto-Turbo timers, and locks."
        )
        self.emergency_reset_btn.clicked.connect(self._on_emergency_reset_clicked)
        safety_row.addWidget(self.emergency_reset_btn, 1)
        tier0_layout.addLayout(safety_row)

        main_layout.addWidget(tier0_card)

        # ------------------------------------------------------------------
        # Tier 1 — Collapsible Preview Diff & H22 Scene Advisor Drawer
        # ------------------------------------------------------------------
        self.tier1_drawer = _CollapsibleDrawer(
            "Preview Diff && Scene Advisor",
            expanded=False,
            parent=content,
        )
        t1 = self.tier1_drawer.content_layout

        diff_header_row = QtWidgets.QHBoxLayout()
        diff_header_row.setSpacing(6)
        self.preview_preset_combo = QtWidgets.QComboBox(self.tier1_drawer.body)
        _configure_compact_combo(self.preview_preset_combo, min_chars=8)
        for preset_id, _label, _delegate in _PRESET_BUTTON_SPECS:
            spec = self._preset_specs.get(preset_id)
            combo_label = spec.label if spec is not None else preset_id
            self.preview_preset_combo.addItem(combo_label, preset_id)
        self.preview_preset_combo.setCurrentIndex(1)  # interactive_lookdev default
        diff_header_row.addWidget(self.preview_preset_combo, 1)

        self.preview_diff_btn = QtWidgets.QPushButton(
            "Preview Diff (Dry-Run)", self.tier1_drawer.body
        )
        _apply_button_icon(self.preview_diff_btn, "karmart_overlays", 14)
        self.preview_diff_btn.clicked.connect(self._on_preview_diff_clicked)
        diff_header_row.addWidget(self.preview_diff_btn)

        self.apply_verified_btn = QtWidgets.QPushButton(
            "Apply Verified", self.tier1_drawer.body
        )
        self.apply_verified_btn.setObjectName("applyVerifiedBtn")
        self.apply_verified_btn.setEnabled(False)
        _apply_button_icon(self.apply_verified_btn, "karmart_final_target", 14)
        self.apply_verified_btn.clicked.connect(self._on_apply_verified_clicked)
        diff_header_row.addWidget(self.apply_verified_btn)
        t1.addLayout(diff_header_row)

        self.preview_summary_label = QtWidgets.QLabel(
            "Run a dry-run preview to inspect exact LOP:Custom attribute diffs before applying.",
            self.tier1_drawer.body,
        )
        self.preview_summary_label.setObjectName("subtleLabel")
        self.preview_summary_label.setWordWrap(True)
        t1.addWidget(self.preview_summary_label)

        self.diff_table = QtWidgets.QTableWidget(0, 4, self.tier1_drawer.body)
        self.diff_table.setHorizontalHeaderLabels(
            ["USD Attribute", "Production", "Viewport Session", "Restart Risk"]
        )
        self.diff_table.setAlternatingRowColors(True)
        self.diff_table.setEditTriggers(
            QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.diff_table.setSelectionBehavior(
            QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.diff_table.verticalHeader().setVisible(False)
        self.diff_table.setMinimumHeight(140)
        self.diff_table.setMaximumHeight(220)
        hdr = self.diff_table.horizontalHeader()
        hdr.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(3, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        t1.addWidget(self.diff_table)

        advisor_row = QtWidgets.QHBoxLayout()
        advisor_row.setSpacing(6)
        advisor_title = QtWidgets.QLabel("H22 SCENE BOTTLENECK ADVISOR", self.tier1_drawer.body)
        advisor_title.setObjectName("sectionHeader")
        advisor_row.addWidget(advisor_title, 1)

        self.scan_advisories_btn = QtWidgets.QPushButton(
            "Scan Scene Bottlenecks", self.tier1_drawer.body
        )
        self.scan_advisories_btn.clicked.connect(self._on_scan_advisories_clicked)
        advisor_row.addWidget(self.scan_advisories_btn)
        t1.addLayout(advisor_row)

        self.telemetry_summary_label = QtWidgets.QLabel(
            "Read-only scan checks Fog Equiangular MIS, scatterinstances Frustum Mask, "
            "Displaced Subdivs, missing tangentu, Principled/VEX fallbacks, flat >500-sibling "
            "hierarchies, Gaussian Splats, Light Tree, Double-Denoise, OptiX cache, and VRAM.",
            self.tier1_drawer.body,
        )
        self.telemetry_summary_label.setObjectName("subtleLabel")
        self.telemetry_summary_label.setWordWrap(True)
        t1.addWidget(self.telemetry_summary_label)

        self.advisories_list = QtWidgets.QListWidget(self.tier1_drawer.body)
        self.advisories_list.setWordWrap(True)
        self.advisories_list.setMinimumHeight(130)
        self.advisories_list.setMaximumHeight(220)
        self.advisories_list.currentItemChanged.connect(self._on_advisory_selection_changed)
        t1.addWidget(self.advisories_list)

        quick_fix_row = QtWidgets.QHBoxLayout()
        quick_fix_row.setSpacing(6)
        self.apply_quick_fix_btn = QtWidgets.QPushButton(
            "Apply Quick-Fix", self.tier1_drawer.body
        )
        self.apply_quick_fix_btn.setObjectName("applyVerifiedBtn")
        self.apply_quick_fix_btn.setEnabled(False)
        self.apply_quick_fix_btn.setToolTip(
            "Apply 1-click zero-restart viewport fix for the selected H22 Scene Advisory."
        )
        self.apply_quick_fix_btn.clicked.connect(self._on_apply_quick_fix_clicked)
        quick_fix_row.addWidget(self.apply_quick_fix_btn, 1)
        t1.addLayout(quick_fix_row)

        main_layout.addWidget(self.tier1_drawer)

        # ------------------------------------------------------------------
        # Tier 2 — Collapsible TD Diagnostics Drawer
        # ------------------------------------------------------------------
        self.tier2_drawer = _CollapsibleDrawer(
            "TD Diagnostics && Ledger",
            expanded=False,
            parent=content,
        )
        t2 = self.tier2_drawer.content_layout

        preflight_row = QtWidgets.QHBoxLayout()
        preflight_row.setSpacing(6)
        preflight_lbl = QtWidgets.QLabel("PREFLIGHT DOCTOR", self.tier2_drawer.body)
        preflight_lbl.setObjectName("sectionHeader")
        preflight_row.addWidget(preflight_lbl, 1)

        self.preflight_btn = QtWidgets.QPushButton(
            "Run Preflight Doctor", self.tier2_drawer.body
        )
        self.preflight_btn.clicked.connect(self._on_preflight_clicked)
        preflight_row.addWidget(self.preflight_btn)
        t2.addLayout(preflight_row)

        self.preflight_output = QtWidgets.QPlainTextEdit(self.tier2_drawer.body)
        self.preflight_output.setReadOnly(True)
        self.preflight_output.setMinimumHeight(130)
        self.preflight_output.setMaximumHeight(220)
        self.preflight_output.setPlaceholderText(
            "Click 'Run Preflight Doctor' to inspect Houdini 22 build, USD version, "
            "Hydra delegates, denoiser, 22.0.429 grid guard, and env vars."
        )
        t2.addWidget(self.preflight_output)

        ledger_row = QtWidgets.QHBoxLayout()
        ledger_row.setSpacing(6)
        ledger_lbl = QtWidgets.QLabel("LATENCY LEDGER (JSONL)", self.tier2_drawer.body)
        ledger_lbl.setObjectName("sectionHeader")
        ledger_row.addWidget(ledger_lbl, 1)

        self.refresh_ledger_btn = QtWidgets.QPushButton(
            "Refresh Ledger", self.tier2_drawer.body
        )
        self.refresh_ledger_btn.clicked.connect(self._on_refresh_ledger_clicked)
        ledger_row.addWidget(self.refresh_ledger_btn)
        t2.addLayout(ledger_row)

        self.ledger_stats_label = QtWidgets.QLabel(
            "Entries: 0 | apply_ms median=UNKNOWN p90=UNKNOWN | scan_ms median=UNKNOWN p90=UNKNOWN",
            self.tier2_drawer.body,
        )
        self.ledger_stats_label.setObjectName("subtleLabel")
        self.ledger_stats_label.setWordWrap(True)
        t2.addWidget(self.ledger_stats_label)

        self.ledger_output = QtWidgets.QPlainTextEdit(self.tier2_drawer.body)
        self.ledger_output.setReadOnly(True)
        self.ledger_output.setMinimumHeight(120)
        self.ledger_output.setMaximumHeight(200)
        self.ledger_output.setPlaceholderText(
            "Click 'Refresh Ledger' to load recent DECISION · VIA · PROOF telemetry entries."
        )
        t2.addWidget(self.ledger_output)

        main_layout.addWidget(self.tier2_drawer)
        main_layout.addStretch(1)

    # ------------------------------------------------------------------
    # Public helpers & state sync
    # ------------------------------------------------------------------

    def selected_viewer_name(self) -> str | None:
        data = self.viewer_combo.currentData()
        if isinstance(data, str) and data.strip():
            return data.strip()
        return None

    def selected_engine(self) -> str:
        data = self.engine_combo.currentData()
        return str(data) if data else "Karma XPU"

    def set_tier1_expanded(self, expanded: bool) -> None:
        self.tier1_drawer.set_expanded(expanded)

    def set_tier2_expanded(self, expanded: bool) -> None:
        self.tier2_drawer.set_expanded(expanded)

    def _set_feedback(self, text: str, tone: str = "info") -> None:
        cleaned = str(text or "").strip()
        if not cleaned:
            self.feedback_label.setText("")
            self.feedback_label.setVisible(False)
            return
        self.feedback_label.setText(cleaned)
        _set_dynamic_prop(self.feedback_label, "feedbackTone", tone)
        self.feedback_label.setVisible(True)

    def refresh_viewers(self) -> tuple[str, ...]:
        """Populate the Solaris Scene Viewer dropdown from ``controller.list_solaris_viewers()``."""
        current_name = self.selected_viewer_name()
        names: list[str] = []
        try:
            viewers = self._controller.list_solaris_viewers() or ()
            for viewer in viewers:
                vname = _extract_viewer_name(viewer)
                if vname and vname not in names:
                    names.append(vname)
        except Exception:
            names = []

        blocker = QtCore.QSignalBlocker(self.viewer_combo)
        try:
            self.viewer_combo.clear()
            if not names:
                self.viewer_combo.addItem("(No Solaris Scene Viewer)", None)
            else:
                for vname in names:
                    self.viewer_combo.addItem(vname, vname)
                if current_name and current_name in names:
                    self.viewer_combo.setCurrentIndex(names.index(current_name))
        finally:
            del blocker

        return tuple(names)

    def refresh_state(self) -> Any | None:
        """Observe live viewer state from the controller and update the HUD."""
        try:
            snapshot = self._controller.observe(viewer_name=self.selected_viewer_name())
            self.apply_snapshot(snapshot)
            return snapshot
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            return None
        except Exception as exc:
            self._set_feedback(f"Observe failed: {exc}", tone="error")
            return None

    def _on_controller_snapshot(self, snapshot: Any) -> None:
        if self._cleaned_up:
            return
        try:
            self.apply_snapshot(snapshot)
        except RuntimeError:
            # Widget already destroyed on C++ side.
            self.cleanup()

    def apply_snapshot(self, snapshot: Any) -> None:
        """Update every HUD indicator and control strictly from ``SessionSnapshot``."""
        if snapshot is None or self._cleaned_up:
            return

        self._snapshot = snapshot
        state_cls = _session_state_cls()
        state = str(getattr(snapshot, "state", state_cls.UNINITIALIZED) or state_cls.UNINITIALIZED)
        observed_delegate = str(getattr(snapshot, "observed_delegate", "") or "").strip()
        active_preset = str(getattr(snapshot, "active_preset_id", "") or "").strip()
        override_active = bool(getattr(snapshot, "override_active", False))
        final_untouched = bool(getattr(snapshot, "final_render_untouched", True))
        camera_locked = bool(getattr(snapshot, "camera_locked", False))
        camera_path = str(getattr(snapshot, "camera_path", "") or "").strip()
        auto_turbo_enabled = bool(getattr(snapshot, "auto_turbo_enabled", False))
        turbo_engaged = bool(getattr(snapshot, "turbo_engaged", False))
        paused = bool(getattr(snapshot, "paused", False))
        clean_overlays = bool(getattr(snapshot, "clean_overlays_active", False))
        show_stats = bool(getattr(snapshot, "show_render_stats", False))
        lopnet_path = str(getattr(snapshot, "lopnet_path", "") or "").strip() or "—"
        settings_prim = str(getattr(snapshot, "settings_prim_path", "") or "").strip() or "—"
        denoiser_mode = str(getattr(snapshot, "denoiser_mode", "UNKNOWN") or "UNKNOWN")
        xpu_summary = str(getattr(snapshot, "xpu_device_summary", "UNKNOWN") or "UNKNOWN")
        last_error = str(getattr(snapshot, "last_error", "") or "").strip()
        message = str(getattr(snapshot, "message", "") or "").strip()
        viewer_name = str(getattr(snapshot, "viewer_name", "") or "").strip()

        # Sync viewer combobox if controller observed a named viewer not yet listed.
        if viewer_name:
            blocker = QtCore.QSignalBlocker(self.viewer_combo)
            try:
                existing_idx = self.viewer_combo.findData(viewer_name)
                if existing_idx >= 0:
                    self.viewer_combo.setCurrentIndex(existing_idx)
                else:
                    if self.viewer_combo.count() == 1 and self.viewer_combo.itemData(0) is None:
                        self.viewer_combo.clear()
                    self.viewer_combo.addItem(viewer_name, viewer_name)
                    self.viewer_combo.setCurrentIndex(self.viewer_combo.count() - 1)
            finally:
                del blocker

        # 1. Delegate & State pill (truthful observed values only)
        short_state, pill_tone = _STATE_LABELS.get(state, (state, "off"))
        if turbo_engaged and state == state_cls.ACTIVE_TURBO_INTERACT:
            short_state = "TURBO"
            pill_tone = "turbo"
        elif "vk" in observed_delegate.lower() and pill_tone == "active":
            pill_tone = "vulkan"

        pill_text = f"{observed_delegate} · {short_state}" if observed_delegate else short_state
        if self.status_pill.text() != pill_text:
            self.status_pill.setText(pill_text)
        _set_dynamic_prop(self.status_pill, "pillTone", pill_tone)

        # 1b. Live GPU / VRAM / Driver / OptiX Health Badge & Warm OptiX action
        vram_risk = str(getattr(snapshot, "vram_eviction_risk", "UNKNOWN") or "UNKNOWN").upper()
        if vram_risk == "CRITICAL":
            vram_tone = "critical"
        elif vram_risk == "WARN":
            vram_tone = "warn"
        elif vram_risk == "OK":
            vram_tone = "ok"
        else:
            vram_tone = "neutral"
        gpu_text = f"GPU: {xpu_summary}"
        if self.gpu_badge.text() != gpu_text:
            self.gpu_badge.setText(gpu_text)
        _set_dynamic_prop(self.gpu_badge, "vramTone", vram_tone)
        optix_ready = getattr(snapshot, "optix_cache_ready", None)
        self.warm_optix_btn.setVisible(optix_ready is False)

        # 1c. Sync Multi-RenderPass selector row when passes exist
        render_passes = tuple(getattr(snapshot, "available_render_passes", ()) or ())
        active_pass = str(getattr(snapshot, "active_render_pass", "") or "").strip()
        self.render_pass_row_widget.setVisible(bool(render_passes))
        if render_passes:
            blocker = QtCore.QSignalBlocker(self.render_pass_combo)
            try:
                existing_passes = [
                    self.render_pass_combo.itemData(i)
                    for i in range(self.render_pass_combo.count())
                ]
                desired_passes = ["", *render_passes]
                if existing_passes != desired_passes:
                    self.render_pass_combo.clear()
                    self.render_pass_combo.addItem("(Default Stage Pass)", "")
                    for p_path in render_passes:
                        short_p = p_path.rsplit("/", 1)[-1] or p_path
                        self.render_pass_combo.addItem(short_p, p_path)
                idx = self.render_pass_combo.findData(active_pass)
                if idx >= 0:
                    self.render_pass_combo.setCurrentIndex(idx)
            finally:
                del blocker

        # 2. Metadata summary line
        usd_flt_tag = (
            " (USD ImageFilter)"
            if bool(getattr(snapshot, "usd_image_filters_detected", False))
            else ""
        )
        self.meta_label.setText(
            f"LOP: {lopnet_path}  ·  Settings: {settings_prim}  ·  "
            f"Denoiser: {denoiser_mode}{usd_flt_tag}"
        )

        # 3. Emerald safety badge
        self.override_badge.setVisible(override_active)
        if final_untouched:
            if self.override_badge.text() != "VIEWPORT OVERRIDE ACTIVE · FINAL RENDER UNTOUCHED":
                self.override_badge.setText("VIEWPORT OVERRIDE ACTIVE · FINAL RENDER UNTOUCHED")
            _set_dynamic_prop(self.override_badge, "safetyTone", "ok")
        else:
            if self.override_badge.text() != "VIEWPORT OVERRIDE ACTIVE · CHECK FINAL RENDER":
                self.override_badge.setText("VIEWPORT OVERRIDE ACTIVE · CHECK FINAL RENDER")
            _set_dynamic_prop(self.override_badge, "safetyTone", "warn")

        # 4. Amber Camera Lock warning bar
        self.camera_lock_bar.setVisible(camera_locked)
        if camera_locked:
            cam_display = camera_path if camera_path else "<locked viewport camera>"
            self.camera_lock_label.setText(f"CAM LOCKED: {cam_display}")

        # 5. Hero 1-click toggle, engine sync, Material Alert, Active Tweaks, & Presets
        is_active_session = state in (
            state_cls.ACTIVE_IDLE,
            state_cls.ACTIVE_TURBO_INTERACT,
            state_cls.ACTIVE_PAUSED,
            state_cls.ACTIVE_DISK_RENDER_YIELD,
        )
        if observed_delegate in ("Karma XPU", "Karma CPU"):
            eng_idx = self.engine_combo.findData(observed_delegate)
            if eng_idx >= 0 and self.engine_combo.currentIndex() != eng_idx:
                blocker = QtCore.QSignalBlocker(self.engine_combo)
                try:
                    self.engine_combo.setCurrentIndex(eng_idx)
                finally:
                    del blocker

        if is_active_session:
            active_eng = observed_delegate or self.selected_engine()
            self.hero_rt_btn.setText(f"RT ON · {active_eng}  (Restore)")
            _set_dynamic_prop(self.hero_rt_btn, "heroState", "on")
            _apply_button_icon(
                self.hero_rt_btn,
                "karmart_turbo" if turbo_engaged else "karmart_rt_power",
                20,
            )
        elif state in (state_cls.DEGRADED, state_cls.UNAVAILABLE):
            self.hero_rt_btn.setText(f"Retry RT · {self.selected_engine()}")
            _set_dynamic_prop(self.hero_rt_btn, "heroState", "degraded")
            _apply_button_icon(self.hero_rt_btn, "karmart_rt_power", 20)
        else:
            self.hero_rt_btn.setText(f"Enable RT · {self.selected_engine()}")
            _set_dynamic_prop(self.hero_rt_btn, "heroState", "off")
            _apply_button_icon(self.hero_rt_btn, "karmart_rt_power", 20)

        materials_visible = bool(getattr(snapshot, "materials_visible", True))
        materials_note = str(getattr(snapshot, "materials_status_note", "") or "").strip()
        self.materials_alert_bar.setVisible(not materials_visible)
        if not materials_visible:
            self.materials_alert_label.setText(
                materials_note or "Viewport materials are suppressed."
            )

        active_tweaks = tuple(getattr(snapshot, "active_tweaks", ()) or ())
        self.active_tweaks_bar.setVisible(bool(active_tweaks))
        if active_tweaks:
            self.active_tweaks_label.setText("Active Tweaks: " + " · ".join(active_tweaks))
        self.boosters_drawer.set_badge(
            f"{len(active_tweaks)} active" if active_tweaks else ""
        )

        for pid, btn in self.preset_buttons.items():
            blocker = QtCore.QSignalBlocker(btn)
            try:
                btn.setChecked(bool(is_active_session and active_preset == pid))
            finally:
                del blocker

        # 6. Checkboxes synced with signal blockers (zero loop risk)
        for checkbox, checked_val in (
            (self.auto_turbo_checkbox, auto_turbo_enabled),
            (self.clean_overlays_checkbox, clean_overlays),
            (self.render_stats_checkbox, show_stats),
        ):
            blocker = QtCore.QSignalBlocker(checkbox)
            try:
                checkbox.setChecked(checked_val)
            finally:
                del blocker

        # 6b. Sync Focus Crop, Res Scale, Freeze VP, Pin Stage, and Solo badges
        focus_crop = str(getattr(snapshot, "focus_crop", "full") or "full")
        blocker = QtCore.QSignalBlocker(self.focus_crop_combo)
        try:
            idx = self.focus_crop_combo.findData(focus_crop)
            if idx >= 0:
                self.focus_crop_combo.setCurrentIndex(idx)
        finally:
            del blocker

        res_scale = float(getattr(snapshot, "resolution_scale", 1.0) or 1.0)
        blocker = QtCore.QSignalBlocker(self.res_scale_combo)
        try:
            for i in range(self.res_scale_combo.count()):
                item_val = self.res_scale_combo.itemData(i)
                if item_val is not None and abs(float(item_val) - res_scale) < 1e-3:
                    self.res_scale_combo.setCurrentIndex(i)
                    break
        finally:
            del blocker

        vp_frozen = bool(getattr(snapshot, "viewport_frozen", False))
        blocker = QtCore.QSignalBlocker(self.freeze_vp_btn)
        try:
            self.freeze_vp_btn.setChecked(vp_frozen)
            self.freeze_vp_btn.setText("Frozen" if vp_frozen else "Freeze")
        finally:
            del blocker

        stage_pinned = bool(getattr(snapshot, "stage_pinned", False))
        blocker = QtCore.QSignalBlocker(self.pin_stage_btn)
        try:
            self.pin_stage_btn.setChecked(stage_pinned)
            self.pin_stage_btn.setText("Pinned" if stage_pinned else "Pin")
        finally:
            del blocker

        solo_geo_n = int(getattr(snapshot, "solo_geometry_count", 0) or 0)
        solo_lgt_n = int(getattr(snapshot, "solo_lights_count", 0) or 0)
        self.solo_geo_btn.setText(f"G({solo_geo_n})" if solo_geo_n > 0 else "Solo G")
        self.solo_lights_btn.setText(f"L({solo_lgt_n})" if solo_lgt_n > 0 else "Solo L")
        self.unsolo_btn.setEnabled(solo_geo_n > 0 or solo_lgt_n > 0)

        lighting_mode = str(getattr(snapshot, "lighting_mode", "scene") or "scene")
        blocker = QtCore.QSignalBlocker(self.lighting_mode_combo)
        try:
            idx = self.lighting_mode_combo.findData(lighting_mode)
            if idx >= 0:
                self.lighting_mode_combo.setCurrentIndex(idx)
        finally:
            del blocker

        purpose_is_proxy = str(getattr(snapshot, "purpose_mode", "render") or "render") == "proxy"
        blocker = QtCore.QSignalBlocker(self.purpose_btn)
        try:
            self.purpose_btn.setChecked(purpose_is_proxy)
        finally:
            del blocker

        ray_clamp = bool(getattr(snapshot, "ray_budget_clamp", False))
        blocker = QtCore.QSignalBlocker(self.ray_clamp_btn)
        try:
            self.ray_clamp_btn.setChecked(ray_clamp)
        finally:
            del blocker

        payload_isolated = bool(getattr(snapshot, "payload_isolated", False))
        blocker = QtCore.QSignalBlocker(self.payload_btn)
        try:
            self.payload_btn.setChecked(payload_isolated)
        finally:
            del blocker

        bbox_count = int(getattr(snapshot, "draw_mode_proxy_count", 0) or 0)
        blocker = QtCore.QSignalBlocker(self.bbox_btn)
        try:
            self.bbox_btn.setChecked(bbox_count > 0)
            self.bbox_btn.setText(f"BBox({bbox_count})" if bbox_count > 0 else "BBox")
        finally:
            del blocker

        snap_count = int(getattr(snapshot, "snapshot_count", 0) or 0)
        self.ab_compare_btn.setText(f"A/B ({snap_count})")
        self.ab_compare_btn.setEnabled(snap_count >= 1)

        # 7. Pause & Disk Render Yield dynamic button text
        self.pause_btn.setText("Resume" if paused else "Pause")
        _apply_button_icon(self.pause_btn, "karmart_rt_power" if paused else "karmart_pause", 15)
        if state == state_cls.ACTIVE_DISK_RENDER_YIELD:
            self.disk_yield_btn.setText("Resume Render")
        else:
            self.disk_yield_btn.setText("Disk Yield")

        # 8. Safety buttons are ALWAYS enabled regardless of state
        self.restore_btn.setEnabled(True)
        self.emergency_reset_btn.setEnabled(True)

        # 9. Sync non-blocking Auto-Turbo QTimer
        self._auto_turbo_enabled = auto_turbo_enabled
        self._sync_auto_turbo_timer()

        # 10. Feedback banner
        if last_error:
            self._set_feedback(last_error, tone="error")
        elif message:
            tone = "warn" if state in (state_cls.DEGRADED, state_cls.UNAVAILABLE) else "info"
            self._set_feedback(message, tone=tone)
        else:
            self._set_feedback("")

    # ------------------------------------------------------------------
    # Auto-Turbo QTimer management & Qt lifecycle hooks
    # ------------------------------------------------------------------

    def _sync_auto_turbo_timer(self) -> None:
        if self._cleaned_up:
            if self._auto_turbo_timer.isActive():
                self._auto_turbo_timer.stop()
            return
        should_run = bool(self._auto_turbo_enabled and self.isVisible())
        if should_run and not self._auto_turbo_timer.isActive():
            self._auto_turbo_timer.start()
        elif not should_run and self._auto_turbo_timer.isActive():
            self._auto_turbo_timer.stop()

    def _on_auto_turbo_tick(self) -> None:
        if self._cleaned_up or not self._auto_turbo_enabled or not self.isVisible():
            self._auto_turbo_timer.stop()
            return
        if self._ticking_auto_turbo:
            return
        self._ticking_auto_turbo = True
        try:
            snapshot = self._controller.tick_auto_turbo(
                viewer_name=self.selected_viewer_name()
            )
            if snapshot is not None and snapshot != self._snapshot:
                self.apply_snapshot(snapshot)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
        except Exception as exc:
            self._set_feedback(f"Auto-Turbo tick error: {exc}", tone="error")
        finally:
            self._ticking_auto_turbo = False

    def showEvent(self, event: QtGui.QShowEvent) -> None:
        super().showEvent(event)
        self._sync_auto_turbo_timer()

    def hideEvent(self, event: QtGui.QHideEvent) -> None:
        super().hideEvent(event)
        self._sync_auto_turbo_timer()

    def cleanup(self) -> None:
        """Stop timers and disconnect controller listeners cleanly (idempotent)."""
        if self._cleaned_up:
            return
        self._cleaned_up = True
        try:
            if self._auto_turbo_timer.isActive():
                self._auto_turbo_timer.stop()
        except RuntimeError:
            pass
        if self._listener_registered and self._controller is not None:
            try:
                self._controller.remove_listener(self._on_controller_snapshot)
            except Exception:
                pass
            self._listener_registered = False

    def closeEvent(self, event: QtGui.QCloseEvent) -> None:
        self.cleanup()
        super().closeEvent(event)

    def deleteLater(self) -> None:
        self.cleanup()
        super().deleteLater()

    # ------------------------------------------------------------------
    # Tier 0 UI action handlers
    # ------------------------------------------------------------------

    def _on_viewer_changed(self, _index: int) -> None:
        self.refresh_state()

    def _on_refresh_clicked(self) -> None:
        self.refresh_viewers()
        self.refresh_state()

    def _on_unlock_orbit_clicked(self) -> None:
        try:
            snap = self._controller.unlock_and_orbit_copy(
                viewer_name=self.selected_viewer_name()
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_hero_rt_clicked(self) -> None:
        try:
            snap = self._controller.toggle(
                viewer_name=self.selected_viewer_name(),
                default_preset="interactive_lookdev",
                delegate_preference=self.selected_engine(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            if self._snapshot is not None:
                self.apply_snapshot(self._snapshot)

    def _on_engine_changed(self, _index: int) -> None:
        state_cls = _session_state_cls()
        cur_state = str(getattr(self._snapshot, "state", "") or "")
        active_preset = str(getattr(self._snapshot, "active_preset_id", "") or "").strip()
        is_active = cur_state in (
            state_cls.ACTIVE_IDLE,
            state_cls.ACTIVE_TURBO_INTERACT,
            state_cls.ACTIVE_PAUSED,
            state_cls.ACTIVE_DISK_RENDER_YIELD,
        )
        if is_active and active_preset != "vulkan_layout":
            try:
                snap = self._controller.activate_preset(
                    active_preset or "interactive_lookdev",
                    viewer_name=self.selected_viewer_name(),
                    delegate_preference=self.selected_engine(),
                    allow_restart=True,
                )
                self.apply_snapshot(snap)
                return
            except _session_error_types() as exc:
                self._set_feedback(str(exc), tone="warn")
                return
        if self._snapshot is not None:
            self.apply_snapshot(self._snapshot)
        else:
            self.hero_rt_btn.setText(
                f"Enable RT · {self.selected_engine()}"
            )

    def _on_show_materials_clicked(self) -> None:
        try:
            snap = self._controller.ensure_materials_visible(
                viewer_name=self.selected_viewer_name(),
                delegate_preference=self.selected_engine(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_reset_tweaks_clicked(self) -> None:
        try:
            snap = self._controller.reset_tweaks(
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_preset_clicked(self, preset_id: str) -> None:
        delegate_pref = (
            "Houdini VK" if preset_id == "vulkan_layout" else self.selected_engine()
        )
        # Keep Tier 1 dry-run preset selector synced for artist convenience.
        combo_idx = self.preview_preset_combo.findData(preset_id)
        if combo_idx >= 0:
            self.preview_preset_combo.setCurrentIndex(combo_idx)

        try:
            snap = self._controller.activate_preset(
                preset_id,
                viewer_name=self.selected_viewer_name(),
                delegate_preference=delegate_pref,
                allow_restart=False,
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            if self._snapshot is not None:
                self.apply_snapshot(self._snapshot)

    def _on_auto_turbo_toggled(self, checked: bool) -> None:
        try:
            snap = self._controller.set_auto_turbo(
                bool(checked),
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            blocker = QtCore.QSignalBlocker(self.auto_turbo_checkbox)
            try:
                self.auto_turbo_checkbox.setChecked(self._auto_turbo_enabled)
            finally:
                del blocker

    def _on_clean_overlays_toggled(self, checked: bool) -> None:
        try:
            snap = self._controller.toggle_clean_overlays(
                enabled=bool(checked),
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            if self._snapshot is not None:
                self.apply_snapshot(self._snapshot)

    def _on_render_stats_toggled(self, checked: bool) -> None:
        try:
            snap = self._controller.set_show_render_stats(
                bool(checked),
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            if self._snapshot is not None:
                self.apply_snapshot(self._snapshot)

    def _on_pause_clicked(self) -> None:
        currently_paused = bool(getattr(self._snapshot, "paused", False))
        try:
            snap = self._controller.set_paused(
                not currently_paused,
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_snapshot_clicked(self) -> None:
        try:
            result = self._controller.quick_snapshot(
                viewer_name=self.selected_viewer_name()
            )
            if isinstance(result, dict):
                saved = str(
                    result.get("output_path")
                    or result.get("path")
                    or result.get("message")
                    or "Snapshot captured."
                )
                ok = bool(result.get("ok", True))
                self._set_feedback(
                    f"Snapshot: {saved}" if ok else f"Snapshot warning: {saved}",
                    tone="ok" if ok else "warn",
                )
            else:
                self._set_feedback("Viewport snapshot captured.", tone="ok")
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_disk_yield_clicked(self) -> None:
        state_cls = _session_state_cls()
        current_state = str(getattr(self._snapshot, "state", ""))
        try:
            if current_state == state_cls.ACTIVE_DISK_RENDER_YIELD:
                snap = self._controller.resume_from_disk_render(
                    viewer_name=self.selected_viewer_name()
                )
            else:
                snap = self._controller.yield_for_disk_render(
                    viewer_name=self.selected_viewer_name()
                )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_restore_clicked(self) -> None:
        try:
            snap = self._controller.restore(viewer_name=self.selected_viewer_name())
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_emergency_reset_clicked(self) -> None:
        try:
            snap = self._controller.emergency_reset(
                viewer_name=self.selected_viewer_name()
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="error")

    def _on_focus_crop_changed(self, _index: int) -> None:
        crop_key = str(self.focus_crop_combo.currentData() or "full")
        try:
            snap = self._controller.set_focus_crop(
                crop_key,
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_res_scale_changed(self, _index: int) -> None:
        scale_val = self.res_scale_combo.currentData()
        if scale_val is None:
            return
        try:
            snap = self._controller.set_resolution_scale(
                float(scale_val),
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_freeze_vp_clicked(self, checked: bool) -> None:
        try:
            snap = self._controller.set_viewport_frozen(
                bool(checked),
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            if self._snapshot is not None:
                self.apply_snapshot(self._snapshot)

    def _on_pin_stage_clicked(self, checked: bool) -> None:
        try:
            snap = self._controller.set_stage_pinned(
                bool(checked),
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            if self._snapshot is not None:
                self.apply_snapshot(self._snapshot)

    def _on_solo_geo_clicked(self) -> None:
        try:
            snap = self._controller.solo_selected_geometry(
                viewer_name=self.selected_viewer_name()
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_solo_lights_clicked(self) -> None:
        try:
            snap = self._controller.solo_selected_lights(
                viewer_name=self.selected_viewer_name()
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_unsolo_clicked(self) -> None:
        try:
            snap = self._controller.clear_solo(
                viewer_name=self.selected_viewer_name()
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_warm_optix_clicked(self) -> None:
        try:
            res = self._controller.launch_xpu_kernel_precompile(
                viewer_name=self.selected_viewer_name()
            )
            msg = str(res.get("message") or "OptiX pre-compile finished.") if isinstance(res, dict) else "OptiX pre-compile finished."
            self._set_feedback(msg, tone="info")
            self.refresh_state()
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_render_pass_changed(self, _index: int) -> None:
        pass_path = str(self.render_pass_combo.currentData() or "")
        try:
            snap = self._controller.set_render_pass(
                pass_path,
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_lighting_mode_changed(self, _index: int) -> None:
        mode = str(self.lighting_mode_combo.currentData() or "scene")
        try:
            snap = self._controller.set_lighting_mode(
                mode,
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_purpose_btn_clicked(self, checked: bool) -> None:
        mode = "proxy" if checked else "render"
        try:
            snap = self._controller.set_purpose_mode(
                mode,
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            if self._snapshot is not None:
                self.apply_snapshot(self._snapshot)

    def _on_ray_clamp_clicked(self, checked: bool) -> None:
        try:
            snap = self._controller.set_ray_budget_clamp(
                bool(checked),
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            if self._snapshot is not None:
                self.apply_snapshot(self._snapshot)

    def _on_payload_btn_clicked(self, checked: bool) -> None:
        try:
            if checked:
                snap = self._controller.isolate_selected_payloads(
                    viewer_name=self.selected_viewer_name()
                )
            else:
                snap = self._controller.restore_all_payloads(
                    viewer_name=self.selected_viewer_name()
                )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            if self._snapshot is not None:
                self.apply_snapshot(self._snapshot)

    def _on_bbox_btn_clicked(self, checked: bool) -> None:
        try:
            if checked:
                snap = self._controller.set_selected_draw_mode(
                    "bounds",
                    viewer_name=self.selected_viewer_name(),
                )
            else:
                snap = self._controller.clear_draw_modes(
                    viewer_name=self.selected_viewer_name(),
                )
            self.apply_snapshot(snap)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            if self._snapshot is not None:
                self.apply_snapshot(self._snapshot)

    def _on_gallery_clicked(self) -> None:
        try:
            res = self._controller.open_render_gallery()
            msg = str(res.get("message") or "") if isinstance(res, dict) else ""
            if msg:
                self._set_feedback(msg, tone="info")
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    def _on_ab_compare_clicked(self) -> None:
        self.open_snapshot_comparator()

    def open_snapshot_comparator(self) -> _SnapshotCompareDialog | None:
        history_fn = getattr(self._controller, "snapshot_history", None)
        entries = list(history_fn() or ()) if callable(history_fn) else []
        if not entries:
            self._set_feedback("Capture at least one Quick Snapshot first to compare.", tone="warn")
            return None
        dlg = getattr(self, "_compare_dialog", None)
        if dlg is None:
            dlg = _SnapshotCompareDialog(entries=entries, parent=self)
            self._compare_dialog = dlg
        else:
            dlg.set_entries(entries)
        dlg.show()
        dlg.raise_()
        return dlg

    def _on_advisory_selection_changed(
        self,
        current: QtWidgets.QListWidgetItem | None,
        _previous: QtWidgets.QListWidgetItem | None,
    ) -> None:
        adv = current.data(QtCore.Qt.ItemDataRole.UserRole) if current is not None else None
        qfix_id = str(getattr(adv, "quick_fix_id", "") or "").strip() if adv is not None else ""
        qfix_lbl = str(getattr(adv, "quick_fix_label", "") or "").strip() if adv is not None else ""
        self.apply_quick_fix_btn.setEnabled(bool(qfix_id))
        self.apply_quick_fix_btn.setText(qfix_lbl or "Apply Quick-Fix")

    def _on_apply_quick_fix_clicked(self) -> None:
        item = self.advisories_list.currentItem()
        adv = item.data(QtCore.Qt.ItemDataRole.UserRole) if item is not None else None
        qfix_id = str(getattr(adv, "quick_fix_id", "") or "").strip() if adv is not None else ""
        if not qfix_id:
            self._set_feedback("Select an advisory with a Quick-Fix action first.", tone="warn")
            return
        try:
            snap = self._controller.apply_advisory_quick_fix(
                qfix_id,
                viewer_name=self.selected_viewer_name(),
            )
            self.apply_snapshot(snap)
            self.run_scene_scan(force_refresh=True)
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")

    # ------------------------------------------------------------------
    # Tier 1: Preview Diff (Dry-Run) & H22 Scene Advisor
    # ------------------------------------------------------------------

    def _on_preview_diff_clicked(self) -> None:
        self.run_preview_diff()

    def run_preview_diff(self, preset_id: str | None = None) -> Any | None:
        """Execute a read-only ``preview_preset`` dry-run and populate the diff table."""
        target_preset = preset_id or str(
            self.preview_preset_combo.currentData() or "interactive_lookdev"
        )
        try:
            preview = self._controller.preview_preset(
                target_preset,
                viewer_name=self.selected_viewer_name(),
            )
        except _session_error_types() as exc:
            self._last_preview = None
            self.apply_verified_btn.setEnabled(False)
            self.preview_summary_label.setText(f"Preview unavailable: {exc}")
            self._set_feedback(str(exc), tone="warn")
            return None

        self._last_preview = preview
        diffs = list(getattr(preview, "diffs", ()) or ())
        binding = getattr(preview, "binding", None)
        warnings = list(getattr(preview, "warnings", ()) or ())
        valid = bool(getattr(preview, "valid", True))
        reason = str(getattr(preview, "reason", "") or "").strip()

        self.diff_table.setRowCount(len(diffs))
        restart_count = 0
        for row, diff in enumerate(diffs):
            attr_name = str(getattr(diff, "usd_attr", ""))
            sdf_type = str(getattr(diff, "sdf_type", ""))
            diff_status = str(getattr(diff, "status", ""))
            triggers_restart = bool(getattr(diff, "triggers_restart", False))
            if triggers_restart:
                restart_count += 1

            prod_short, prod_full = _format_diff_value(getattr(diff, "production_value", None))
            prop_short, prop_full = _format_diff_value(getattr(diff, "proposed_value", None))

            attr_item = QtWidgets.QTableWidgetItem(attr_name)
            attr_item.setToolTip(f"{attr_name} ({sdf_type}) · status: {diff_status}")

            prod_item = QtWidgets.QTableWidgetItem(prod_short)
            prod_item.setToolTip(prod_full)

            sess_item = QtWidgets.QTableWidgetItem(prop_short)
            sess_item.setToolTip(f"{prop_full} (status: {diff_status})")

            risk_label = "Restarts Karma" if triggers_restart else "Zero-Restart"
            risk_item = QtWidgets.QTableWidgetItem(risk_label)
            risk_font = risk_item.font()
            risk_font.setBold(triggers_restart)
            risk_item.setFont(risk_font)
            risk_item.setForeground(
                QtGui.QColor("#fbbf24" if triggers_restart else "#4ade80")
            )

            self.diff_table.setItem(row, 0, attr_item)
            self.diff_table.setItem(row, 1, prod_item)
            self.diff_table.setItem(row, 2, sess_item)
            self.diff_table.setItem(row, 3, risk_item)

        settings_path = getattr(binding, "settings_prim_path", "—") if binding else "—"
        binding_src = getattr(binding, "source", "—") if binding else "—"
        status_note = (
            f"VERIFIED ZERO-RESTART ({len(diffs)} attrs)"
            if valid and restart_count == 0
            else f"BLOCKED ({restart_count} restart attr(s)): {reason}"
        )
        summary_lines = [
            f"Preset: {target_preset} · Target: {settings_path} ({binding_src}) · {status_note}"
        ]
        if warnings:
            summary_lines.append("Warnings: " + " | ".join(warnings))
        self.preview_summary_label.setText("\n".join(summary_lines))
        self.apply_verified_btn.setEnabled(valid)
        self.tier1_drawer.set_badge(f"{len(diffs)} diff")
        return preview

    def _on_apply_verified_clicked(self) -> None:
        self.apply_verified_preview()

    def apply_verified_preview(self) -> Any | None:
        """Apply the currently verified dry-run preview without triggering restarts."""
        if self._last_preview is None or not bool(getattr(self._last_preview, "valid", False)):
            self._set_feedback("Run a valid Preview Diff before applying.", tone="warn")
            return None

        preset_id = str(getattr(self._last_preview, "preset_id", "interactive_lookdev"))
        delegate_pref = (
            "Houdini VK" if preset_id == "vulkan_layout" else self.selected_engine()
        )
        try:
            snap = self._controller.activate_preset(
                preset_id,
                viewer_name=self.selected_viewer_name(),
                delegate_preference=delegate_pref,
                allow_restart=False,
            )
            self.apply_snapshot(snap)
            return snap
        except _session_error_types() as exc:
            self._set_feedback(str(exc), tone="warn")
            return None

    def _on_scan_advisories_clicked(self) -> None:
        self.run_scene_scan(force_refresh=True)

    def run_scene_scan(self, *, force_refresh: bool = False) -> tuple[Any, list[Any]] | None:
        """Run read-only H22 stage bottleneck analysis and populate the advisories list."""
        try:
            try:
                telemetry, advisories = self._controller.scan_advisories(
                    viewer_name=self.selected_viewer_name(),
                    force_refresh=force_refresh,
                )
            except TypeError:
                telemetry, advisories = self._controller.scan_advisories(
                    viewer_name=self.selected_viewer_name()
                )
        except _session_error_types() as exc:
            self.telemetry_summary_label.setText(f"Scene scan unavailable: {exc}")
            self._set_feedback(str(exc), tone="warn")
            return None

        prim_count = getattr(telemetry, "prim_count", 0)
        truncated = bool(getattr(telemetry, "truncated", False))
        mesh_count = getattr(telemetry, "mesh_count", 0)
        subdiv_count = getattr(telemetry, "subdiv_count", 0)
        volume_count = getattr(telemetry, "volume_count", 0)
        light_count = getattr(telemetry, "light_count", 0)
        instancer_count = getattr(telemetry, "instancer_count", 0)
        scan_ms = getattr(telemetry, "scan_ms", 0.0)
        trunc_note = " (truncated)" if truncated else ""

        self.telemetry_summary_label.setText(
            f"Prims: {prim_count}{trunc_note} | Meshes: {mesh_count} (Subdiv: {subdiv_count}) | "
            f"Volumes: {volume_count} | Lights: {light_count} | Instancers: {instancer_count} | "
            f"Scan: {float(scan_ms):.1f} ms"
        )

        self.advisories_list.clear()
        self.apply_quick_fix_btn.setEnabled(False)
        self.apply_quick_fix_btn.setText("Apply Quick-Fix")
        if not advisories:
            item = QtWidgets.QListWidgetItem(
                "[OK] No Karma/Solaris bottlenecks detected on the active stage."
            )
            item.setForeground(QtGui.QColor("#86efac"))
            self.advisories_list.addItem(item)
            self.tier1_drawer.set_badge("0 advisories")
            return telemetry, list(advisories)

        for adv in advisories:
            sev = str(getattr(adv, "severity", "info")).upper()
            title = str(getattr(adv, "title", "Advisory"))
            mechanism = str(getattr(adv, "mechanism", ""))
            recommendation = str(getattr(adv, "recommendation", ""))
            triggers_restart = bool(getattr(adv, "triggers_restart", False))
            target_paths = list(getattr(adv, "target_paths", ()) or ())
            qfix_lbl = str(getattr(adv, "quick_fix_label", "") or "").strip()
            risk_tag = "Restarts Karma" if triggers_restart else "Zero-Restart"

            lines = [f"[{sev}] {title} ({risk_tag})"]
            if mechanism:
                lines.append(f"  Cause: {mechanism}")
            if recommendation:
                lines.append(f"  Action: {recommendation}")
            if qfix_lbl:
                lines.append(f"  Quick-Fix: {qfix_lbl}")
            if target_paths:
                sample = ", ".join(target_paths[:3])
                extra = f" (+{len(target_paths) - 3} more)" if len(target_paths) > 3 else ""
                lines.append(f"  Targets: {sample}{extra}")

            item = QtWidgets.QListWidgetItem("\n".join(lines))
            item.setData(QtCore.Qt.ItemDataRole.UserRole, adv)
            if triggers_restart or sev in ("WARNING", "WARN", "ERROR", "CRITICAL"):
                item.setForeground(QtGui.QColor("#fde68a"))
            else:
                item.setForeground(QtGui.QColor("#bae6fd"))
            self.advisories_list.addItem(item)

        self.tier1_drawer.set_badge(f"{len(advisories)} advisories")
        return telemetry, list(advisories)

    # ------------------------------------------------------------------
    # Tier 2: TD Diagnostics (Preflight Doctor & Latency Ledger)
    # ------------------------------------------------------------------

    def _on_preflight_clicked(self) -> None:
        self.run_preflight_doctor()

    def run_preflight_doctor(self) -> Any | None:
        """Run read-only Houdini 22 preflight checks and render structured diagnostics."""
        try:
            report = self._controller.run_preflight(
                viewer_name=self.selected_viewer_name()
            )
        except _session_error_types() as exc:
            self.preflight_output.setPlainText(f"Preflight failed: {exc}")
            self._set_feedback(str(exc), tone="warn")
            return None

        status = str(getattr(report, "status", "UNKNOWN"))
        h_ver = getattr(report, "houdini_version", None) or "UNKNOWN"
        py_ver = getattr(report, "python_version", None) or "UNKNOWN"
        usd_ver = getattr(report, "usd_version", None) or "UNKNOWN"
        delegates = list(getattr(report, "available_delegates", ()) or ())
        denoiser = getattr(report, "recommended_denoiser", "UNKNOWN")
        grid_guard = bool(getattr(report, "reference_grid_guard_needed", False))
        checks = list(getattr(report, "checks", ()) or ())
        env_diag = dict(getattr(report, "env_diagnostics", {}) or {})
        warnings = list(getattr(report, "warnings", ()) or ())

        hw = getattr(report, "hardware", None)
        hw_badge = getattr(hw, "summary_badge", "UNKNOWN") if hw is not None else "UNKNOWN"
        panes_follow = getattr(report, "panes_follow_current_node", None)

        lines: list[str] = [
            f"Status:        {status}",
            f"Houdini Build: {h_ver}",
            f"Python:        {py_ver}",
            f"OpenUSD:       {usd_ver}",
            f"Hardware:      {hw_badge}",
            f"Delegates:     {', '.join(delegates) if delegates else 'None detected'}",
            (
                f"Capabilities:  XPU={bool(getattr(report, 'karma_xpu_available', False))}  "
                f"CPU={bool(getattr(report, 'karma_cpu_available', False))}  "
                f"VK={bool(getattr(report, 'vulkan_available', False))}"
            ),
            f"Denoiser:      {denoiser}",
            f"Stage Follow:  {panes_follow}",
            f"22.0.429 Grid: {'GUARD REQUIRED' if grid_guard else 'Not required'}",
            "",
            "Checks:",
        ]
        for chk in checks:
            chk_status = str(getattr(chk, "status", "INFO")).upper()
            chk_name = str(getattr(chk, "name", ""))
            chk_detail = str(getattr(chk, "detail", ""))
            lines.append(f"  [{chk_status:<4}] {chk_name}: {chk_detail}")

        if env_diag:
            lines.append("")
            lines.append("Environment Diagnostics:")
            for key, val in env_diag.items():
                lines.append(f"  {key} = {val if val is not None else 'UNSET'}")

        if warnings:
            lines.append("")
            lines.append("Warnings:")
            for warn in warnings:
                lines.append(f"  - {warn}")

        self.preflight_output.setPlainText("\n".join(lines))
        self.tier2_drawer.set_badge(status)
        return report

    def _on_refresh_ledger_clicked(self) -> None:
        self.refresh_ledger()

    def refresh_ledger(self, limit: int = 15) -> dict[str, Any]:
        """Load JSONL LatencyLedger stats and recent DECISION · VIA · PROOF entries."""
        ledger = getattr(self._controller, "ledger", None)
        if ledger is None:
            self.ledger_stats_label.setText("Ledger unavailable on controller.")
            self.ledger_output.setPlainText("No LatencyLedger attached.")
            return {}

        try:
            stats = dict(ledger.summary_stats() or {})
            recent = list(ledger.read_recent(limit=limit) or [])
        except Exception as exc:
            self.ledger_stats_label.setText(f"Ledger read error: {exc}")
            self.ledger_output.setPlainText("")
            return {}

        count = stats.get("count", 0)
        apply_med = stats.get("apply_ms_median", "UNKNOWN")
        apply_p90 = stats.get("apply_ms_p90", "UNKNOWN")
        scan_med = stats.get("scan_ms_median", "UNKNOWN")
        scan_p90 = stats.get("scan_ms_p90", "UNKNOWN")
        ledger_path = getattr(ledger, "ledger_path", "")

        self.ledger_stats_label.setText(
            f"Entries: {count} | apply_ms median={apply_med} p90={apply_p90} | "
            f"scan_ms median={scan_med} p90={scan_p90}"
        )

        if not recent:
            self.ledger_output.setPlainText(
                f"No ledger entries recorded yet.\nPath: {ledger_path}"
            )
            return stats

        lines: list[str] = [f"Path: {ledger_path}", ""]
        for entry in reversed(recent):
            ts = str(entry.get("timestamp_utc", "UNKNOWN"))
            decision = str(entry.get("decision", "UNKNOWN"))
            via = str(entry.get("via", "UNKNOWN"))
            proof = str(entry.get("proof", "UNKNOWN"))
            event = str(entry.get("event", "UNKNOWN"))
            preset = str(entry.get("preset_id", "UNKNOWN"))
            delegate = str(entry.get("observed_delegate", "UNKNOWN"))
            apply_ms = entry.get("apply_ms", "UNKNOWN")
            scan_ms = entry.get("scan_ms", "UNKNOWN")
            lines.append(
                f"{ts} | {decision} · {via} · {proof}\n"
                f"  event={event} preset={preset} delegate={delegate} "
                f"apply_ms={apply_ms} scan_ms={scan_ms}"
            )

        self.ledger_output.setPlainText("\n".join(lines))
        return stats


class _SnapshotCompareDialog(QtWidgets.QDialog):
    """Lightweight non-modal side-by-side & A/B snapshot comparator."""

    def __init__(
        self,
        entries: list[dict[str, Any]] | None = None,
        parent: QtWidgets.QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Karma RT · Snapshot A/B Compare")
        self.resize(760, 460)
        self.setStyleSheet(_PANEL_STYLESHEET)
        self._entries: list[dict[str, Any]] = []

        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        ctrl_row = QtWidgets.QHBoxLayout()
        ctrl_row.setSpacing(8)
        ctrl_row.addWidget(QtWidgets.QLabel("A:", self), 0)
        self.combo_a = QtWidgets.QComboBox(self)
        _configure_compact_combo(self.combo_a, min_chars=12)
        self.combo_a.currentIndexChanged.connect(self._render_selected)
        ctrl_row.addWidget(self.combo_a, 1)

        self.flip_btn = QtWidgets.QPushButton("Flip A ↔ B", self)
        self.flip_btn.clicked.connect(self._flip_ab)
        ctrl_row.addWidget(self.flip_btn, 0)

        ctrl_row.addWidget(QtWidgets.QLabel("B:", self), 0)
        self.combo_b = QtWidgets.QComboBox(self)
        _configure_compact_combo(self.combo_b, min_chars=12)
        self.combo_b.currentIndexChanged.connect(self._render_selected)
        ctrl_row.addWidget(self.combo_b, 1)
        root.addLayout(ctrl_row)

        img_row = QtWidgets.QHBoxLayout()
        img_row.setSpacing(8)

        col_a = QtWidgets.QVBoxLayout()
        self.img_label_a = QtWidgets.QLabel("No image A", self)
        self.img_label_a.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.img_label_a.setMinimumSize(320, 220)
        self.meta_a = QtWidgets.QLabel("", self)
        self.meta_a.setObjectName("subtleLabel")
        self.meta_a.setWordWrap(True)
        col_a.addWidget(self.img_label_a, 1)
        col_a.addWidget(self.meta_a, 0)
        img_row.addLayout(col_a, 1)

        col_b = QtWidgets.QVBoxLayout()
        self.img_label_b = QtWidgets.QLabel("No image B", self)
        self.img_label_b.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.img_label_b.setMinimumSize(320, 220)
        self.meta_b = QtWidgets.QLabel("", self)
        self.meta_b.setObjectName("subtleLabel")
        self.meta_b.setWordWrap(True)
        col_b.addWidget(self.img_label_b, 1)
        col_b.addWidget(self.meta_b, 0)
        img_row.addLayout(col_b, 1)

        root.addLayout(img_row, 1)
        self.set_entries(entries or [])

    def set_entries(self, entries: list[dict[str, Any]]) -> None:
        self._entries = list(entries)
        for combo in (self.combo_a, self.combo_b):
            blocker = QtCore.QSignalBlocker(combo)
            try:
                combo.clear()
                for idx, entry in enumerate(self._entries):
                    preset = str(entry.get("preset_id") or "off")
                    light = str(entry.get("lighting_mode") or "scene")
                    scale = int(round(float(entry.get("resolution_scale", 1.0) or 1.0) * 100))
                    combo.addItem(f"#{idx + 1} · {preset} ({light}, {scale}%)", idx)
            finally:
                del blocker
        if len(self._entries) >= 2:
            self.combo_a.setCurrentIndex(len(self._entries) - 2)
            self.combo_b.setCurrentIndex(len(self._entries) - 1)
        elif len(self._entries) == 1:
            self.combo_a.setCurrentIndex(0)
            self.combo_b.setCurrentIndex(0)
        self._render_selected()

    def _flip_ab(self) -> None:
        idx_a = self.combo_a.currentIndex()
        idx_b = self.combo_b.currentIndex()
        self.combo_a.setCurrentIndex(idx_b)
        self.combo_b.setCurrentIndex(idx_a)

    def _render_one(self, idx: Any, img_lbl: QtWidgets.QLabel, meta_lbl: QtWidgets.QLabel) -> None:
        if not isinstance(idx, int) or idx < 0 or idx >= len(self._entries):
            img_lbl.setPixmap(QtGui.QPixmap())
            img_lbl.setText("No snapshot selected")
            meta_lbl.setText("")
            return
        entry = self._entries[idx]
        path = str(entry.get("path") or "")
        pixmap = QtGui.QPixmap(path) if path else QtGui.QPixmap()
        if not pixmap.isNull():
            target_sz = img_lbl.size()
            w = max(280, target_sz.width())
            h = max(200, target_sz.height())
            img_lbl.setPixmap(
                pixmap.scaled(
                    w,
                    h,
                    QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                    QtCore.Qt.TransformationMode.SmoothTransformation,
                )
            )
            img_lbl.setText("")
        else:
            img_lbl.setPixmap(QtGui.QPixmap())
            img_lbl.setText(f"Missing image:\n{path}")
        meta_lbl.setText(
            f"preset={entry.get('preset_id') or 'off'} · delegate={entry.get('delegate') or '—'} · "
            f"light={entry.get('lighting_mode') or 'scene'} · {entry.get('timestamp_utc', '')}"
        )

    def _render_selected(self) -> None:
        self._render_one(self.combo_a.currentData(), self.img_label_a, self.meta_a)
        self._render_one(self.combo_b.currentData(), self.img_label_b, self.meta_b)


def create_panel(
    controller: Any = None,
    parent: QtWidgets.QWidget | None = None,
) -> KarmaRTPanelWidget:
    """Instantiate and return a KarmaRT Houdini 22 PySide6 panel widget."""
    return KarmaRTPanelWidget(controller=controller, parent=parent)


__all__ = [
    "KarmaRTPanelWidget",
    "_SnapshotCompareDialog",
    "create_panel",
]
