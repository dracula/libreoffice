#!/usr/bin/env python3
"""Query a running isolated LibreOffice instance for Dracula theme values."""

from __future__ import annotations

import json
import sys

import uno
from com.sun.star.beans import PropertyValue


EXPECTED_COLORS = {
    "DocColor": 0x282A36,
    "CalcGrid": 0x44475A,
    "CalcCellFocus": 0xBD93F9,
    "CalcComments": 0xFFB86C,
    "CalcText": 0xF8F8F2,
    "CalcValue": 0x8BE9FD,
    "CalcFormula": 0x50FA7B,
    "WindowColor": 0x282A36,
    "WindowTextColor": 0xF8F8F2,
    "AccentColor": 0xBD93F9,
    "MenuHighlightColor": 0xBD93F9,
}


def configuration(context, path: str):
    provider = context.ServiceManager.createInstanceWithContext(
        "com.sun.star.configuration.ConfigurationProvider", context
    )
    argument = PropertyValue()
    argument.Name = "nodepath"
    argument.Value = path
    return provider.createInstanceWithArguments(
        "com.sun.star.configuration.ConfigurationAccess", (argument,)
    )


def main() -> int:
    pipe_name = sys.argv[1] if len(sys.argv) > 1 else "dracula_theme_verify"
    keep_running = "--keep-running" in sys.argv[2:]
    local_context = uno.getComponentContext()
    resolver = local_context.ServiceManager.createInstanceWithContext(
        "com.sun.star.bridge.UnoUrlResolver", local_context
    )
    context = resolver.resolve(
        f"uno:pipe,name={pipe_name};urp;StarOffice.ComponentContext"
    )

    colors = configuration(context, "/org.openoffice.Office.UI/ColorScheme")
    if not colors.ColorSchemes.hasByName("Dracula"):
        raise AssertionError("Dracula is missing from LibreOffice's color schemes")
    if colors.CurrentColorScheme != "Dracula":
        raise AssertionError(
            f"Dracula is registered but {colors.CurrentColorScheme!r} is active"
        )

    scheme = colors.ColorSchemes.getByName("Dracula")

    appearance = configuration(
        context, "/org.openoffice.Office.Common/Appearance"
    )
    if appearance.ApplicationAppearance != 2:
        raise AssertionError("LibreOffice is not using forced dark appearance")
    if appearance.LibreOfficeTheme != 1:
        raise AssertionError("LibreOffice custom theme support is not enabled")
    actual = {}
    for name, expected in EXPECTED_COLORS.items():
        value = scheme.getByName(name).Color
        actual[name] = f"#{value:06X}"
        if value != expected:
            raise AssertionError(
                f"{name} is #{value:06X}; expected #{expected:06X}"
            )

    palette = configuration(
        context, "/org.openoffice.Office.Paths/Paths/Palette"
    )
    palette_paths = tuple(palette.InternalPaths.getElementNames())
    if not any("Dracula-LibreOffice.oxt/palettes" in path for path in palette_paths):
        raise AssertionError("the extension's bundled palette path is not registered")

    desktop = context.ServiceManager.createInstanceWithContext(
        "com.sun.star.frame.Desktop", context
    )
    document = desktop.loadComponentFromURL(
        "private:factory/scalc", "_blank", 0, ()
    )
    if not document.supportsService("com.sun.star.sheet.SpreadsheetDocument"):
        raise AssertionError("Calc did not create a spreadsheet document")
    document.close(True)

    print(
        json.dumps(
            {
                "active_scheme": colors.CurrentColorScheme,
                "application_appearance": "dark",
                "colors": actual,
                "palette_path": next(
                    path
                    for path in palette_paths
                    if "Dracula-LibreOffice.oxt/palettes" in path
                ),
                "calc_document": "created",
            },
            indent=2,
            sort_keys=True,
        )
    )
    if not keep_running:
        desktop.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
