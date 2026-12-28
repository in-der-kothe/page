Title: FreeCAD per MCP steuern – Schritt für Schritt mit Mistral Vibe
Date: 2026-12-27 15:24
Category: Blog
Slug: freecad-mcp-vibe
lang: de
status: published
Tags: FreeCAD, MCP, CAD, 3D, Mistral, Vibe, KI

![Kothe-Keychain – konstruiertes CAD-Modell, gerendert als SVG](/3d/kothe-keychain.svg)

# FreeCAD per MCP steuern – Schritt für Schritt mit Mistral Vibe

Ich habe angefangen, CAD-Modelle nicht mehr nur von Hand in FreeCAD zu erstellen, sondern die Entwicklung einem KI-Agenten zu überlassen: Ich beschreibe in natürlicher Sprache, was ich haben möchte, und der Agent konstruiert das Modell in FreeCAD – inklusive Export als STL/STEP. Das Werkzeug dafür ist **MCP** (Model Context Protocol): ein offener Standard, über den LLM-Clients Werkzeuge wie einen FreeCAD-Server ansprechen können. Ich nutze dafür **Vibe**, die CLI von Mistral. Weil MCP offen ist, sollte derselbe FreeCAD-Server auch mit anderen LLM-Clients funktionieren, die MCP unterstützen (z. B. Claude Code, Codex oder Gemini CLI) – die Einrichtung dort ist analog, nur der Client-Teil differsiert.

In diesem Post zeige ich Schritt für Schritt, wie ich eine FreeCAD-Instanz per MCP bediene.

## Voraussetzungen

- **FreeCAD 26.3** als AppImage (z. B. `FreeCAD_26.3-Linux-x86_64.AppImage`)
- **Vibe** installiert: `uv tool install mistral-vibe` (API-Key liegt in `~/.vibe/.env`)
- **uv** bzw. `uvx` (kommt mit Vibe/Python-Tooling)
- Das Paket **freecad-mcp** (PyPI bzw. [github.com/neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp)) – wird per `uvx` gestartet, muss also nicht manuell installiert werden

## Schritt 1: FreeCAD starten (GUI + Addon)

Das AppImage ausführbar machen und starten:

```bash
chmod +x FreeCAD_26.3-Linux-x86_64.AppImage
./FreeCAD_26.3-Linux-x86_64.AppImage
```

Damit der MCP-Server andocken kann, braucht FreeCAD das **FreeCADMCP-Addon**. Das liegt im freecad-mcp-Repo unter `addon/FreeCADMCP` und wird in das User-Mod-Verzeichnis der AppImage-Version kopiert:

```bash
git clone https://github.com/neka-nat/freecad-mcp.git
cp -av freecad-mcp/addon/FreeCADMCP/ ~/.local/share/FreeCAD/v26-3/Mod/
```

Beim Start von FreeCAD öffnet das Addon automatisch einen **XML-RPC-Server auf Port 9875** – das ist die Brücke, über die der MCP-Server später mit der laufenden FreeCAD-Instanz spricht.

## Schritt 2: MCP-Server in Vibe konfigurieren

In `~/.vibe/config.toml` einen stdio-MCP-Server eintragen:

```toml
[[mcp_servers]]
name = "freecad"
transport = "stdio"
command = "uvx"
args = ["freecad-mcp"]
```

Danach Vibe neu starten (`vibe`), dann `vibe /mcp` aufrufen – der Server sollte als verbunden angezeigt werden.

## Schritt 3: FreeCAD vom Agenten ansprechen

Jetzt kann ich Vibe in natürlicher Sprache bitten, etwas in FreeCAD zu tun, z. B.:

> „Liste die offenen Dokumente in FreeCAD auf und zeige mir die Objekte im aktiven Dokument mit Screenshot. Dann baue eine Platte 70 × 34 × 4 mm mit gerundeten Ecken, einem Ø-6-mm-Loch für den Schlüsselring und einer ‚KOTHE‘-Gravur auf der Oberseite. Exportiere das Ergebnis als STL, STEP und FCStd nach `content/3d/`.“

Der Agent sieht die MCP-Tools (`list_documents`, `get_objects`, `execute_code`, …), ruft sie auf und führt den nötigen FreeCAD-Python-Code in der laufenden Instanz aus. Screenshots der Ansicht kommen als Bilder zurück, sodass man sieht, was passiert.

## Schritt 4 (optional): Ohne laufende GUI – headless

Es gibt auch Tools, die **ohne GUI** arbeiten (`execute_code_headless`): Sie starten einen eigenen `freecadcmd`-Prozess. Der MCP-Server sucht `freecadcmd` dafür im **PATH** (oder als Flatpak, oder per `--freecadcmd`-Argument). Ein AppImage liefert standardmäßig keine `freecadcmd`-Datei im PATH – deshalb habe ich das AppImage einmalig entpackt:

```bash
./FreeCAD_26.3-Linux-x86_64.AppImage --appimage-extract   # legt ./squashfs-root/ an
./squashfs-root/usr/bin/freecadcmd --version
```

Damit der MCP-Server diese Binary findet, entweder Symlink in einen PATH-Ordner:

```bash
ln -s /home/marc/local/squashfs-root/usr/bin/freecadcmd ~/.local/bin/freecadcmd
```

oder explizit in der Config:

```toml
args = ["freecad-mcp", "--freecadcmd", "/home/marc/local/squashfs-root/usr/bin/freecadcmd"]
```

Danach laufen headless-Tools auch ohne gestartete GUI. Skripte lassen sich dann auch direkt in der Shell ausführen:

```bash
squashfs-root/usr/bin/freecadcmd content/3d/kothe-keychain.py
```

## Beispiel: Kothe-Keychain

Als Beispiel habe ich den Agenten ein Keychain-Modell bauen lassen (Prompt siehe oben). Das Ergebnis ist ein gültiger Solid: Platte **70 × 34 × 4 mm**, Ecken mit 6 mm verrundet, Loch Ø 6 mm für den Ring, „KOTHE“ 0,8 mm tief in die Oberseite graviert, Volumen ca. **9050 mm³**.

Die konstruierten CAD-Dateien liegen in diesem Artikel-Ordner und sind über die Site erreichbar:

- [kothe-keychain.stl](/3d/kothe-keychain.stl) (Mesh, 122 KB)
- [kothe-keychain.step](/3d/kothe-keychain.step) (CAD-Austauschformat, 124 KB)
- [kothe-keychain.FCStd](/3d/kothe-keychain.FCStd) (natives FreeCAD-Dokument, 39 KB)
- [kothe-keychain.py](/3d/kothe-keychain.py) (Generator-Skript, das das Modell erzeugt)
- [kothe-keychain.svg](/3d/kothe-keychain.svg) (2D-Rendering, siehe oben)

Es handelt sich um konstruierte CAD-Modelle bzw. reine Modelldaten.

## Grenzen & Hinweise

- **GUI-Modus:** `execute_code` läuft auf dem GUI-Thread – bei längeren Operationen friert die FreeCAD-Oberfläche vorübergehend ein, und ein harter OCCT-Crash beendet die GUI samt Bridge. Dafür gibt es den headless-Modus, bei dem nur der Hilfsprozess abstürzen kann.
- **Port 9875:** Pro laufender FreeCAD-Instanz gibt es eine Bridge; der MCP-Server verbindet sich zu `localhost:9875`.
- **AppImage ohne Entpackung:** `freecadcmd` ist nicht im PATH – headless-Tools schlagen dann mit „freecadcmd not found“ fehl. Entpacken (oder `--freecadcmd` konfigurieren) löst das.
- **Versionen:** Addon und MCP-Server müssen zusammenpassen (das Addon meldet sonst eine Protocol-Warnung).
- **Andere LLMs:** MCP ist ein offener Standard – derselbe freecad-mcp-Server lässt sich auch in anderen MCP-fähigen Clients einbinden; nur die Client-Konfiguration unterscheidet sich.
