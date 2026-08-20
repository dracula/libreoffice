#!/usr/bin/env python3
"""Activate the installed Dracula scheme through LibreOffice's configuration API."""

from __future__ import annotations

import sys


SCHEME_NAME = "Dracula"
COLOR_SCHEME_PATH = "/org.openoffice.Office.UI/ColorScheme"
APPEARANCE_PATH = "/org.openoffice.Office.Common/Appearance"


def property_value(name: str, value: object):
    from com.sun.star.beans import PropertyValue

    argument = PropertyValue()
    argument.Name = name
    argument.Value = value
    return argument


def update_access(provider, path: str):
    return provider.createInstanceWithArguments(
        "com.sun.star.configuration.ConfigurationUpdateAccess",
        (property_value("nodepath", path),),
    )


def enabled_theme_value(current_value: object, uno_module):
    """Return the enabled value used by this LibreOffice configuration schema.

    LibreOffice 25.2 stores LibreOfficeTheme as a boolean. LibreOffice 25.8
    changed it to the ThemeState short enum, where 1 means enabled.
    """

    if isinstance(current_value, bool):
        return True
    return uno_module.Any("short", 1)


def theme_is_enabled(value: object) -> bool:
    if isinstance(value, bool):
        return value
    return value == 1


def main() -> int:
    try:
        import uno
    except ImportError:
        print(
            "Python's LibreOffice UNO module is unavailable; select Dracula "
            "manually in Tools > Options > LibreOffice > Appearance.",
            file=sys.stderr,
        )
        return 2

    context = uno.getComponentContext()
    if len(sys.argv) > 1 and sys.argv[1].startswith("uno:"):
        resolver = context.ServiceManager.createInstanceWithContext(
            "com.sun.star.bridge.UnoUrlResolver", context
        )
        context = resolver.resolve(sys.argv[1])
    provider = context.ServiceManager.createInstanceWithContext(
        "com.sun.star.configuration.ConfigurationProvider", context
    )

    colors = update_access(provider, COLOR_SCHEME_PATH)
    if not colors.ColorSchemes.hasByName(SCHEME_NAME):
        print(
            "The Dracula extension is installed but its color scheme is not registered.",
            file=sys.stderr,
        )
        return 1

    colors.CurrentColorScheme = SCHEME_NAME
    colors.commitChanges()

    appearance = update_access(provider, APPEARANCE_PATH)
    appearance.ApplicationAppearance = uno.Any("short", 2)  # AppearanceMode::DARK
    appearance.LibreOfficeTheme = enabled_theme_value(
        appearance.LibreOfficeTheme, uno
    )
    appearance.commitChanges()

    verify = update_access(provider, COLOR_SCHEME_PATH)
    if verify.CurrentColorScheme != SCHEME_NAME:
        print("LibreOffice did not retain Dracula as the active scheme.", file=sys.stderr)
        return 1

    appearance_verify = update_access(provider, APPEARANCE_PATH)
    if appearance_verify.ApplicationAppearance != 2:
        print("LibreOffice did not retain dark appearance mode.", file=sys.stderr)
        return 1
    if not theme_is_enabled(appearance_verify.LibreOfficeTheme):
        print("LibreOffice's custom theme support is not enabled.", file=sys.stderr)
        return 1

    print("Activated Dracula and LibreOffice's dark appearance.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
