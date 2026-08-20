#!/usr/bin/env python3
"""Static package, palette, and contrast checks for the Dracula OXT."""

from __future__ import annotations

import math
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree


OOR = "http://openoffice.org/2001/registry"
NAME = f"{{{OOR}}}name"
REQUIRED_FILES = {
    "META-INF/manifest.xml",
    "Paths.xcu",
    "description.xml",
    "description.txt",
    "dracula.xcu",
    "palettes/dracula.soc",
    "LICENSE",
}
REQUIRED_COLORS = {
    "DocColor": 0x282A36,
    "FontColor": 0xF8F8F2,
    "WriterTextGrid": 0x44475A,
    "WriterFieldShadings": 0x44475A,
    "WriterIdxShadings": 0x44475A,
    "WriterDirectCursor": 0xF8F8F2,
    "WriterSectionBoundaries": 0x44475A,
    "WriterPageBreaks": 0x6272A4,
    "WriterHeaderFooterMark": 0x8BE9FD,
    "WriterNonPrintChars": 0x6272A4,
    "HTMLSGML": 0x8BE9FD,
    "HTMLComment": 0x50FA7B,
    "HTMLKeyword": 0xFF5555,
    "HTMLUnknown": 0xF8F8F2,
    "CalcGrid": 0x44475A,
    "CalcCellFocus": 0xBD93F9,
    "CalcComments": 0xFFB86C,
    "CalcHiddenColRow": 0xFF79C6,
    "CalcTextOverflow": 0xFF5555,
    "CalcValue": 0x8BE9FD,
    "CalcFormula": 0x50FA7B,
    "CalcText": 0xF8F8F2,
    "DrawGrid": 0x44475A,
    "Author1": 0xFF5555,
    "Author2": 0x50FA7B,
    "Author3": 0x8BE9FD,
    "Author4": 0xFFB86C,
    "Author5": 0xBD93F9,
    "Author6": 0xFF79C6,
    "Author7": 0xF1FA8C,
    "Author8": 0x6272A4,
    "Author9": 0xF8F8F2,
    "WindowColor": 0x282A36,
    "WindowTextColor": 0xF8F8F2,
    "ButtonColor": 0x44475A,
    "ButtonTextColor": 0xF8F8F2,
    "AccentColor": 0xBD93F9,
    "MenuHighlightColor": 0xBD93F9,
    "MenuHighlightTextColor": 0x282A36,
}
REQUIRED_VISIBLE = {
    "Links",
    "LinksVisited",
    "Shadow",
    "WriterFieldShadings",
    "WriterIdxShadings",
    "WriterDirectCursor",
    "CalcHiddenColRow",
    "CalcTextOverflow",
    "DrawGrid",
}


def luminance(color: int) -> float:
    channels = ((color >> shift) & 0xFF for shift in (16, 8, 0))
    linear = []
    for channel in channels:
        value = channel / 255
        linear.append(
            value / 12.92
            if value <= 0.04045
            else math.pow((value + 0.055) / 1.055, 2.4)
        )
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(first: int, second: int) -> float:
    lighter, darker = sorted((luminance(first), luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def main() -> int:
    package = Path(sys.argv[1] if len(sys.argv) > 1 else "dist/Dracula-LibreOffice.oxt")
    with zipfile.ZipFile(package) as archive:
        names = set(archive.namelist())
        missing = REQUIRED_FILES - names
        if missing:
            raise AssertionError(f"missing package files: {sorted(missing)}")
        expected_entries = REQUIRED_FILES | {"META-INF/", "palettes/"}
        unexpected = names - expected_entries
        if unexpected:
            raise AssertionError(f"unexpected package files: {sorted(unexpected)}")
        theme_xml = archive.read("dracula.xcu")
        palette_xml = archive.read("palettes/dracula.soc")
        description_xml = archive.read("description.xml")

    description = ElementTree.fromstring(description_xml)
    minimum = next(
        element
        for element in description.iter()
        if element.tag.endswith("LibreOffice-minimal-version")
    ).attrib["value"]
    if tuple(map(int, minimum.split("."))) < (25, 8):
        raise AssertionError(
            "the Color-based theme schema requires LibreOffice 25.8 or newer"
        )

    root = ElementTree.fromstring(theme_xml)
    scheme = next(
        node
        for node in root.iter("node")
        if node.attrib.get(NAME) == "Dracula"
    )
    actual = {}
    visible = {}
    for node in scheme.findall("node"):
        value = node.find("prop/value")
        if value is not None and value.text:
            actual[node.attrib[NAME]] = int(value.text)
        for prop in node.findall("prop"):
            if prop.attrib.get(NAME) == "IsVisible":
                visible_value = prop.find("value")
                visible[node.attrib[NAME]] = (
                    visible_value is not None and visible_value.text == "true"
                )

    for name, expected in REQUIRED_COLORS.items():
        if actual.get(name) != expected:
            raise AssertionError(
                f"{name} is {actual.get(name)!r}; expected #{expected:06X}"
            )

    for name in REQUIRED_VISIBLE:
        if not visible.get(name):
            raise AssertionError(f"{name} must explicitly set IsVisible=true")

    contrast_pairs = {
        "window text": (actual["WindowTextColor"], actual["WindowColor"], 4.5),
        "button text": (actual["ButtonTextColor"], actual["ButtonColor"], 4.5),
        "menu highlight text": (
            actual["MenuHighlightTextColor"],
            actual["MenuHighlightColor"],
            4.5,
        ),
        "Calc focus": (actual["CalcCellFocus"], actual["DocColor"], 3.0),
    }
    for label, (foreground, background, minimum) in contrast_pairs.items():
        ratio = contrast(foreground, background)
        if ratio < minimum:
            raise AssertionError(f"{label} contrast is only {ratio:.2f}:1")

    palette = ElementTree.fromstring(palette_xml)
    palette_names = [element.attrib.get("{http://openoffice.org/2000/drawing}name") for element in palette]
    if "Yellow " in palette_names or "Yellow" not in palette_names:
        raise AssertionError("the palette contains the old trailing-space Yellow name")

    print(
        f"Validated {package}: {len(actual)} explicit theme colors, "
        f"{len(palette_names)} palette colors, WCAG contrast checks passed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
