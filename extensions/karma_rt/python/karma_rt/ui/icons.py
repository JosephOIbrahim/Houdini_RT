"""Semantic dark-UI SVG icon suite and QIcon loader for KarmaRT (Houdini 22)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

ICONS_DIR: Path = Path(__file__).resolve().parents[3] / "houdini" / "config" / "Icons"

# Every SVG uses pure SVG 1.1 primitives with explicit dark-UI strokes/fills so
# both Houdini's icon cache and PySide6 QSvg render crisp at HiDPI 16px-32px.
_SVG_HEADER = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
    'width="24" height="24" fill="none" stroke-linecap="round" stroke-linejoin="round">'
)
_SVG_BG = (
    '<rect x="1.5" y="1.5" width="21" height="21" rx="5" '
    'fill="#16181D" stroke="#2D3340" stroke-width="1.2"/>'
)

ICON_SVGS: dict[str, str] = {
    "karmart_rt_power": (
        _SVG_HEADER
        + _SVG_BG
        + '<path d="M8.5 7.3A6 6 0 1 0 15.5 7.3" stroke="#38BDF8" stroke-width="2.2"/>'
        + '<line x1="12" y1="5.2" x2="12" y2="11.2" stroke="#38BDF8" stroke-width="2.2"/>'
        + '<circle cx="17.5" cy="6.5" r="2.1" fill="#34D399" stroke="none"/>'
        + "</svg>\n"
    ),
    "karmart_draft_bolt": (
        _SVG_HEADER
        + _SVG_BG
        + '<polygon points="13.2,4.5 6.8,13.2 11.4,13.2 10.6,19.5 17.2,10.8 12.6,10.8" '
        'fill="#22D3EE" fill-opacity="0.22" stroke="#22D3EE" stroke-width="1.9"/>'
        + "</svg>\n"
    ),
    "karmart_lookdev_mat": (
        _SVG_HEADER
        + _SVG_BG
        + '<circle cx="12" cy="12" r="6.3" fill="#10B981" fill-opacity="0.2" '
        'stroke="#34D399" stroke-width="2"/>'
        + '<path d="M9.2 9.4A3.6 3.6 0 0 1 13.8 7.8" stroke="#A7F3D0" stroke-width="1.8"/>'
        + '<circle cx="15" cy="15" r="1.4" fill="#34D399" stroke="none"/>'
        + "</svg>\n"
    ),
    "karmart_final_target": (
        _SVG_HEADER
        + _SVG_BG
        + '<circle cx="12" cy="12" r="5.6" stroke="#FBBF24" stroke-width="1.8"/>'
        + '<line x1="12" y1="4.4" x2="12" y2="7.2" stroke="#FBBF24" stroke-width="1.8"/>'
        + '<line x1="12" y1="16.8" x2="12" y2="19.6" stroke="#FBBF24" stroke-width="1.8"/>'
        + '<line x1="4.4" y1="12" x2="7.2" y2="12" stroke="#FBBF24" stroke-width="1.8"/>'
        + '<line x1="16.8" y1="12" x2="19.6" y2="12" stroke="#FBBF24" stroke-width="1.8"/>'
        + '<polyline points="9.6,12.1 11.3,13.8 14.8,10.2" stroke="#FDE68A" stroke-width="2"/>'
        + "</svg>\n"
    ),
    "karmart_vulkan_prism": (
        _SVG_HEADER
        + _SVG_BG
        + '<polygon points="12,5 18.2,16.8 5.8,16.8" '
        'fill="#A78BFA" fill-opacity="0.18" stroke="#A78BFA" stroke-width="1.9"/>'
        + '<line x1="12" y1="5" x2="12" y2="16.8" stroke="#DDD6FE" stroke-width="1.4"/>'
        + '<line x1="8.8" y1="12.6" x2="15.2" y2="12.6" stroke="#A78BFA" stroke-width="1.4"/>'
        + "</svg>\n"
    ),
    "karmart_clay_ao": (
        _SVG_HEADER
        + _SVG_BG
        + '<circle cx="12" cy="12" r="6.2" fill="#9CA3AF" fill-opacity="0.22" '
        'stroke="#D4D4D8" stroke-width="1.9"/>'
        + '<path d="M12 5.8A6.2 6.2 0 0 1 12 18.2A3.8 6.2 0 0 0 12 5.8" '
        'fill="#6B7280" fill-opacity="0.65" stroke="none"/>'
        + "</svg>\n"
    ),
    "karmart_turbo": (
        _SVG_HEADER
        + _SVG_BG
        + '<polyline points="6.5,7.8 11,12 6.5,16.2" stroke="#22D3EE" stroke-width="2.2"/>'
        + '<polyline points="12.2,7.8 16.7,12 12.2,16.2" stroke="#38BDF8" stroke-width="2.2"/>'
        + '<circle cx="18.2" cy="7.2" r="1.4" fill="#22D3EE" stroke="none"/>'
        + "</svg>\n"
    ),
    "karmart_materials_on": (
        _SVG_HEADER
        + _SVG_BG
        + '<circle cx="10.5" cy="12.8" r="5.2" fill="#34D399" fill-opacity="0.28" '
        'stroke="#34D399" stroke-width="1.9"/>'
        + '<path d="M16.8 5.2L17.4 7.1L19.3 7.7L17.4 8.3L16.8 10.2L16.2 8.3L14.3 7.7L16.2 7.1Z" '
        'fill="#FDE68A" stroke="none"/>'
        + "</svg>\n"
    ),
    "karmart_crop": (
        _SVG_HEADER
        + _SVG_BG
        + '<polyline points="6,9.5 6,6 9.5,6" stroke="#FBBF24" stroke-width="2"/>'
        + '<polyline points="14.5,6 18,6 18,9.5" stroke="#FBBF24" stroke-width="2"/>'
        + '<polyline points="18,14.5 18,18 14.5,18" stroke="#FBBF24" stroke-width="2"/>'
        + '<polyline points="9.5,18 6,18 6,14.5" stroke="#FBBF24" stroke-width="2"/>'
        + '<rect x="9.2" y="9.2" width="5.6" height="5.6" stroke="#FDE68A" stroke-width="1.4"/>'
        + "</svg>\n"
    ),
    "karmart_light_mode": (
        _SVG_HEADER
        + _SVG_BG
        + '<circle cx="12" cy="12" r="3.4" fill="#FBBF24" fill-opacity="0.3" '
        'stroke="#FBBF24" stroke-width="1.9"/>'
        + '<line x1="12" y1="5.2" x2="12" y2="6.8" stroke="#FBBF24" stroke-width="1.8"/>'
        + '<line x1="12" y1="17.2" x2="12" y2="18.8" stroke="#FBBF24" stroke-width="1.8"/>'
        + '<line x1="5.2" y1="12" x2="6.8" y2="12" stroke="#FBBF24" stroke-width="1.8"/>'
        + '<line x1="17.2" y1="12" x2="18.8" y2="12" stroke="#FBBF24" stroke-width="1.8"/>'
        + '<line x1="7.2" y1="7.2" x2="8.4" y2="8.4" stroke="#FBBF24" stroke-width="1.8"/>'
        + '<line x1="15.6" y1="15.6" x2="16.8" y2="16.8" stroke="#FBBF24" stroke-width="1.8"/>'
        + '<line x1="16.8" y1="7.2" x2="15.6" y2="8.4" stroke="#FBBF24" stroke-width="1.8"/>'
        + '<line x1="8.4" y1="15.6" x2="7.2" y2="16.8" stroke="#FBBF24" stroke-width="1.8"/>'
        + "</svg>\n"
    ),
    "karmart_proxy_cube": (
        _SVG_HEADER
        + _SVG_BG
        + '<polygon points="12,5.3 18,8.6 18,15.4 12,18.7 6,15.4 6,8.6" '
        'stroke="#93C5FD" stroke-width="1.8"/>'
        + '<polyline points="6,8.6 12,11.8 18,8.6" stroke="#93C5FD" stroke-width="1.6"/>'
        + '<line x1="12" y1="11.8" x2="12" y2="18.7" stroke="#93C5FD" stroke-width="1.6"/>'
        + "</svg>\n"
    ),
    "karmart_freeze": (
        _SVG_HEADER
        + _SVG_BG
        + '<line x1="12" y1="5.2" x2="12" y2="18.8" stroke="#7DD3FC" stroke-width="1.9"/>'
        + '<line x1="6.1" y1="8.6" x2="17.9" y2="15.4" stroke="#7DD3FC" stroke-width="1.9"/>'
        + '<line x1="17.9" y1="8.6" x2="6.1" y2="15.4" stroke="#7DD3FC" stroke-width="1.9"/>'
        + '<circle cx="12" cy="12" r="2.2" fill="#BAE6FD" stroke="none"/>'
        + "</svg>\n"
    ),
    "karmart_pin": (
        _SVG_HEADER
        + _SVG_BG
        + '<path d="M9 6.5H15L14 11L16.5 13.5H7.5L10 11Z" '
        'fill="#5EEAD4" fill-opacity="0.25" stroke="#5EEAD4" stroke-width="1.8"/>'
        + '<line x1="12" y1="13.5" x2="12" y2="19" stroke="#5EEAD4" stroke-width="2"/>'
        + "</svg>\n"
    ),
    "karmart_payload": (
        _SVG_HEADER
        + _SVG_BG
        + '<polygon points="12,5.5 18,8.8 12,12.1 6,8.8" '
        'fill="#93C5FD" fill-opacity="0.25" stroke="#93C5FD" stroke-width="1.7"/>'
        + '<polyline points="6,12.3 12,15.6 18,12.3" stroke="#60A5FA" stroke-width="1.7"/>'
        + '<polyline points="6,15.5 12,18.8 18,15.5" stroke="#3B82F6" stroke-width="1.7"/>'
        + "</svg>\n"
    ),
    "karmart_solo": (
        _SVG_HEADER
        + _SVG_BG
        + '<circle cx="12" cy="12" r="3.4" fill="#FDE047" fill-opacity="0.3" '
        'stroke="#FACC15" stroke-width="1.9"/>'
        + '<path d="M6.2 12A5.8 5.8 0 0 1 12 6.2" stroke="#93C5FD" stroke-width="1.7"/>'
        + '<path d="M17.8 12A5.8 5.8 0 0 1 12 17.8" stroke="#93C5FD" stroke-width="1.7"/>'
        + "</svg>\n"
    ),
    "karmart_snapshot": (
        _SVG_HEADER
        + _SVG_BG
        + '<rect x="5.5" y="7.8" width="13" height="9.8" rx="2" stroke="#E4E4E7" stroke-width="1.8"/>'
        + '<path d="M9 7.8L10.2 5.8H13.8L15 7.8" stroke="#E4E4E7" stroke-width="1.6"/>'
        + '<circle cx="12" cy="12.7" r="2.7" fill="#38BDF8" fill-opacity="0.3" '
        'stroke="#38BDF8" stroke-width="1.7"/>'
        + "</svg>\n"
    ),
    "karmart_gallery": (
        _SVG_HEADER
        + _SVG_BG
        + '<rect x="5.3" y="6.5" width="5.6" height="11" rx="1.2" '
        'fill="#38BDF8" fill-opacity="0.22" stroke="#38BDF8" stroke-width="1.7"/>'
        + '<rect x="13.1" y="6.5" width="5.6" height="11" rx="1.2" '
        'fill="#34D399" fill-opacity="0.22" stroke="#34D399" stroke-width="1.7"/>'
        + "</svg>\n"
    ),
    "karmart_optix_warm": (
        _SVG_HEADER
        + _SVG_BG
        + '<path d="M12.6 5.2C15.8 8 17 10.6 17 13.1A5 5 0 1 1 7 13.1'
        'C7 10.8 8.3 8.8 10.1 7.6C10.1 9.5 11.4 10.5 12.2 10.7C11.6 9 11.9 7.1 12.6 5.2Z" '
        'fill="#FB923C" fill-opacity="0.25" stroke="#FB923C" stroke-width="1.8"/>'
        + "</svg>\n"
    ),
    "karmart_overlays": (
        _SVG_HEADER
        + _SVG_BG
        + '<path d="M5.2 12C7 8.8 9.3 7.3 12 7.3C14.7 7.3 17 8.8 18.8 12'
        'C17 15.2 14.7 16.7 12 16.7C9.3 16.7 7 15.2 5.2 12Z" '
        'stroke="#CBD5E1" stroke-width="1.8"/>'
        + '<circle cx="12" cy="12" r="2.2" fill="#38BDF8" stroke="none"/>'
        + "</svg>\n"
    ),
    "karmart_pause": (
        _SVG_HEADER
        + _SVG_BG
        + '<rect x="7.8" y="6.8" width="3" height="10.4" rx="1" fill="#FBBF24" stroke="none"/>'
        + '<rect x="13.2" y="6.8" width="3" height="10.4" rx="1" fill="#FBBF24" stroke="none"/>'
        + "</svg>\n"
    ),
    "karmart_yield": (
        _SVG_HEADER
        + _SVG_BG
        + '<rect x="6" y="14.2" width="12" height="4" rx="1.2" '
        'fill="#FB923C" fill-opacity="0.25" stroke="#FB923C" stroke-width="1.7"/>'
        + '<line x1="12" y1="5.4" x2="12" y2="12" stroke="#FDBA74" stroke-width="2"/>'
        + '<polyline points="9.2,9.5 12,12.4 14.8,9.5" stroke="#FDBA74" stroke-width="2"/>'
        + "</svg>\n"
    ),
    "karmart_restore": (
        _SVG_HEADER
        + _SVG_BG
        + '<path d="M7.3 9.4A5.8 5.8 0 1 1 6.7 14.5" stroke="#4ADE80" stroke-width="2.1"/>'
        + '<polyline points="6.2,6.2 6.6,9.8 10.2,9.4" stroke="#4ADE80" stroke-width="2.1"/>'
        + "</svg>\n"
    ),
    "karmart_reset": (
        _SVG_HEADER
        + _SVG_BG
        + '<circle cx="12" cy="12" r="6" fill="#EF4444" fill-opacity="0.18" '
        'stroke="#F87171" stroke-width="1.9"/>'
        + '<line x1="9.4" y1="9.4" x2="14.6" y2="14.6" stroke="#FCA5A5" stroke-width="2"/>'
        + '<line x1="14.6" y1="9.4" x2="9.4" y2="14.6" stroke="#FCA5A5" stroke-width="2"/>'
        + "</svg>\n"
    ),
}

ALL_KARMART_ICONS: tuple[str, ...] = tuple(ICON_SVGS.keys())

_ICON_CACHE: dict[tuple[int, str], Any] = {}


def icon_file_path(name: str) -> Path:
    """Return the path to ``<name>.svg`` inside ``houdini/config/Icons``."""
    stem = str(name or "").strip()
    if stem.lower().endswith(".svg"):
        stem = stem[:-4]
    return ICONS_DIR / f"{stem}.svg"


def write_all_svg_icons(target_dir: Path | None = None) -> list[Path]:
    """Write all KarmaRT SVG icons deterministically to disk."""
    dest_dir = ICONS_DIR if target_dir is None else Path(target_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name, svg_text in ICON_SVGS.items():
        path = dest_dir / f"{name}.svg"
        if not path.exists() or path.read_text(encoding="utf-8") != svg_text:
            path.write_text(svg_text, encoding="utf-8")
        written.append(path)
    return written


def load_qicon(name: str) -> Any:
    """Load a ``QtGui.QIcon`` for ``name``, cached per active ``QApplication``."""
    from PySide6 import QtGui, QtWidgets

    app = QtWidgets.QApplication.instance()
    app_id = id(app) if app is not None else 0
    stem = str(name or "").strip()
    if stem.lower().endswith(".svg"):
        stem = stem[:-4]
    cache_key = (app_id, stem)
    cached = _ICON_CACHE.get(cache_key)
    if cached is not None:
        return cached

    path = icon_file_path(stem)
    if not path.is_file() and stem in ICON_SVGS:
        write_all_svg_icons()
    icon = QtGui.QIcon(str(path)) if path.is_file() else QtGui.QIcon()
    _ICON_CACHE[cache_key] = icon
    return icon


__all__ = [
    "ALL_KARMART_ICONS",
    "ICONS_DIR",
    "ICON_SVGS",
    "icon_file_path",
    "load_qicon",
    "write_all_svg_icons",
]
