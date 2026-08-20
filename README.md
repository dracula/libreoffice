# Dracula for [LibreOffice](https://www.libreoffice.org)

> A complete Dracula theme for the LibreOffice interface, documents, and Calc.

![Dracula running in LibreOffice Calc](./calc-screenshot.png)

This version uses LibreOffice's supported extension system. It replaces the old
installer that edited `registrymodifications.xcu` directly, adds the UI colors
used by current LibreOffice releases, and covers newer Calc colors such as the
cell focus, comments, hidden rows/columns, and text-overflow indicators.

## Install

LibreOffice 25.8 or newer is required. That release uses the current color
scheme format and provides the full set of interface keys used by this package.

From a source checkout on Linux or macOS, close LibreOffice and run:

```sh
./install.sh
```

The installer builds the extension, installs it for the current user, and
activates Dracula automatically when LibreOffice's Python/UNO module is
available.

If you received a prebuilt `Dracula-LibreOffice.oxt`, close LibreOffice and open
that file with LibreOffice, or add it from **Tools > Extensions**. Restart
LibreOffice afterward. If another saved scheme remains active, choose
**Dracula** under **Tools > Options > LibreOffice > Appearance**. In older
releases this page may be called **Application Colors**.

See [INSTALL.md](./INSTALL.md) for manual installation, troubleshooting,
building, and removal.

## What is themed

- Calc canvas, grid, focus, comments, references, formula/value highlighting,
  page breaks, protected cells, and overflow/hidden-cell indicators
- LibreOffice windows, menus, fields, buttons, selection accents, disabled
  states, borders, and separators
- Document background, text, links, spelling/grammar marks, and shadows
- BASIC and SQL editor colors
- The Dracula color palette in every LibreOffice color picker

Application colors change the editing interface. They do not rewrite explicit
cell formatting or change how a spreadsheet prints or exports.

## Development

Build the extension:

```sh
./build.sh
```

The resulting package is `dist/Dracula-LibreOffice.oxt`.

Build it and run the static package, palette, contrast, and activation
compatibility checks:

```sh
./test.sh
```

## Team

This theme is maintained by the following people and a bunch of
[awesome contributors](https://github.com/dracula/libreoffice/graphs/contributors).

| [![Ellie Clifford](https://github.com/eleanor-clifford.png?size=100)](https://github.com/eleanor-clifford) | [![Matthias Thym](https://github.com/totoroot.png?size=100)](https://github.com/totoroot) |
| --- | --- |
| Ellie Clifford | Matthias Thym |

## Community

- [X / Twitter](https://twitter.com/draculatheme)
- [GitHub Discussions](https://github.com/dracula/dracula-theme/discussions)
- [Discord](https://draculatheme.com/discord-invite)

## License

[MIT License](./LICENSE)
