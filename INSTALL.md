# Installing Dracula for LibreOffice

## Requirements

- LibreOffice 25.8 or newer
- All LibreOffice windows closed during installation

## Install a prebuilt extension

The `.oxt` package contains both the application/Calc theme and the Dracula
palette. No files need to be copied into LibreOffice's installation directory,
and `registrymodifications.xcu` must not be edited manually.

These steps apply when you have received or downloaded a prebuilt
`Dracula-LibreOffice.oxt`. A source checkout does not contain a generated
package until `./build.sh` or `./install.sh` has been run.

1. Open `Dracula-LibreOffice.oxt` with LibreOffice, or use
   **Tools > Extensions > Add**.
2. Restart LibreOffice.
3. Open Calc and choose **Dracula** from
   **Tools > Options > LibreOffice > Appearance** if it is not already active.
4. Select **Dark** for the appearance mode when LibreOffice has not selected it
   automatically.

The page was named **Application Colors** in some earlier LibreOffice releases.

## Install from a source checkout

On Linux or macOS:

```sh
git clone https://github.com/dracula/libreoffice.git
cd libreoffice
./install.sh
```

The script refuses to continue while LibreOffice is running. It builds and
installs a user extension with `unopkg`; it no longer performs line-based edits
on the LibreOffice profile.

To build without installing:

```sh
./build.sh
```

Then install `dist/Dracula-LibreOffice.oxt` through **Tools > Extensions**. This
is also the recommended route on Windows, Flatpak, and Snap installations.

## Verify

After restarting LibreOffice:

- **Tools > Extensions** lists **Dracula Theme for LibreOffice**.
- **Tools > Options > LibreOffice > Appearance** lists **Dracula**.
- LibreOffice color pickers list the **dracula** palette.
- Calc has a `#282A36` canvas, `#44475A` grid, `#BD93F9` focus accent,
  `#F8F8F2` text, `#8BE9FD` values, and `#50FA7B` formulas when value
  highlighting is enabled.

## Troubleshooting

### Dracula is installed but another scheme is active

An existing user selection has higher priority than an extension's default.
Select **Dracula** manually on the Appearance/Application Colors page, apply the
change, close every LibreOffice window, and start Calc again.

### Only the sheet changed, not the interface

Current LibreOffice versions separate appearance mode from the selected color
scheme. Set appearance to **Dark**, ensure **Dracula** is the selected scheme,
and restart. The modern package includes explicit window, menu, field, button,
and accent colors that the old theme did not provide.

### The palette is missing

Do not copy `dracula.soc` into `Program Files` or another system directory. The
extension registers its bundled `palettes/` directory automatically. Remove an
older Dracula extension, reinstall this `.oxt`, and restart LibreOffice.

### Explicitly formatted cells did not change

That is expected. Application colors affect the editor canvas and automatic
display colors; they intentionally do not overwrite a document's saved cell
styles or direct formatting.

## Remove

Before removing the extension, select another color scheme and appearance mode
under **Tools > Options > LibreOffice > Appearance**. The activation helper
changes those user preferences, and removing an extension does not restore their
previous values automatically.

Remove **Dracula Theme for LibreOffice** from **Tools > Extensions**. If
`unopkg` is available on your command line, the equivalent command is:

```sh
unopkg remove org.draculatheme.libreoffice
```

Restart LibreOffice afterward. The registered palette path is removed together
with the extension.
