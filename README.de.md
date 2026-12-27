# WhisperX Subtitle Workbench

[English](README.md) · **Deutsch** · [Türkçe](README.tr.md)

**Version 0.10.0** · [Änderungen](CHANGELOG.md)

Ein Windows-Programm für **Untertitel aus Reden** (WhisperX), **Liedtexte passend zum Song** (MMS_FA) und den **Wort-für-Wort-Vergleich von Transkripten**. Dazu kommt ein **Plugin für DaVinci Resolve**. Die Oberfläche gibt es auf Deutsch, Englisch und Türkisch.

![Hauptfenster](docs/images/main-window.png)

Du ziehst Video- oder Audiodateien ins Fenster, und die Workbench erstellt `.srt`-Untertitel. Ihre Regeln vermeiden einzelne Wörter am Satzende, Artikel am Zeilenende und zu lange Untertitel. Ein Lücken-Check findet laute Stellen ohne Text, ein Score-Check findet Wörter, die schlecht zum Ton passen. Der Vergleichsbericht zeigt, welches Modell oder welche Einstellung besser erkennt.

> Die Bildschirmfotos zeigen die englische Oberfläche; unter *Einstellungen → Allgemein* lässt sie sich auf Deutsch umstellen.

---

## Inhalt

- [Installation (Windows)](#installation-windows)
- [Funktionen](#funktionen)
- [Sicher aktualisieren](#sicher-aktualisieren)
- [Deinstallation](#deinstallation)
- [Bedienung](#bedienung)
- [Transkripte vergleichen](#transkripte-vergleichen)
- [DaVinci Resolve](#davinci-resolve)
- [Einstellungen](#einstellungen)
- [Sprache der Oberfläche und Übersetzungen](#sprache-der-oberfläche-und-übersetzungen)
- [Kommandozeile](#kommandozeile)
- [Fehlersuche](#fehlersuche)
- [Voraussetzungen und Abhängigkeiten](#voraussetzungen-und-abhängigkeiten)
- [Aufbau des Projekts](#aufbau-des-projekts)
- [Lizenz und Danksagung](#lizenz-und-danksagung)

---

## Installation (Windows)

1. **Herunterladen:** [WhisperX-Subtitle-Workbench.zip](https://github.com/fardem/WhisperX-Subtitle-Workbench/releases/latest/download/WhisperX-Subtitle-Workbench.zip) (das neueste Release).
2. **Entpacken:** Rechtsklick auf die ZIP-Datei → *Alle extrahieren*. Ein Doppelklick öffnet die ZIP-Datei nur; von dort startet `install.bat` nicht.
3. **Doppelklick auf `install.bat`** im entpackten Ordner. Windows warnt eventuell, weil die Datei aus dem Internet kommt: *Weitere Informationen* → *Trotzdem ausführen*.
4. Fehlt Python, fragt das schwarze Fenster, ob Python 3.13 mit winget installiert werden soll: mit `J` antworten. Administratorrechte sind nicht nötig.
5. Das Fenster des Installers listet, was es gefunden hat und was es tun wird. Vor dem Klick auf den blauen Knopf ändert es nichts.

![Installer](docs/images/installer.png)

Der Installer:
- installiert nach `C:\WhisperX-Subtitle-Workbench` (*Ändern …* wählt einen anderen Ordner). Einen Ordner, in dem schon eine Workbench mit `venv` liegt, repariert er an Ort und Stelle.
- installiert ffmpeg und bei Bedarf die Microsoft Visual C++ Runtime mit winget, jeweils nach einem Häkchen in der Liste.
- wählt die PyTorch-Version für die Grafikkarte: `cu128` für RTX 20xx–50xx und GTX 16xx, `cu126` für GTX 9xx/10xx und Titan V, die CPU-Version ohne NVIDIA-Karte. Bei `cu126` stellt er die *Genauigkeit* auf `int8`, bei der CPU-Version das *Gerät* auf `cpu` – nur, wo noch der Vorgabewert steht.
- installiert die getesteten Paketversionen aus `constraints.txt`.
- legt Verknüpfungen auf dem Desktop und im Startmenü an, lädt das Whisper-Modell und installiert das Plugin für DaVinci Resolve – jeweils nach einem Häkchen.

Nach der Installation in einen anderen Ordner brauchst du den entpackten Ordner nicht mehr. Bricht die Installation ab, starte `install.bat` erneut: Es macht weiter. Einzelheiten stehen in `install.log`.

Für eine Installation ohne `install.bat` siehe [Manuelle Installation](#manuelle-installation).

---

## Funktionen

- **Rede → SRT** mit WhisperX, mit Anfang und Ende jedes Worts.
- **Drei Modi:** *Satzweise*, *Wort-für-Wort* und *Raw* (die WhisperX-Abschnitte).
- **Flickerfree:** Die Untertitelspur in DaVinci Resolve hat in kurzen Pausen keine leeren Frames.
- **Je Sprache:** eigener Prompt, Füllwörter, Ersetzungen, Abkürzungen und auf Wunsch ein eigenes Modell.
- **Lyrics:** richtet einen vorhandenen Liedtext am Ton aus, je Zeile oder je Wort.
- **JSON → SRT:** baut die Untertitel mit anderem Layout neu, ohne neue Transkription.
- **Lücken-Check:** listet laute Stellen ohne Text.
- **Score-Check:** listet Wörter, die wahrscheinlich falsch erkannt sind.
- **Vergleichsbericht** (HTML) aus zwei Transkripten und einer Referenz, mit abspielbaren Stellen.
- **DaVinci Resolve:** transkribiert die Timeline und legt die Untertitel auf eine Untertitelspur.
- **Installation, Update und Deinstallation** per Doppelklick, dazu eine Systemprüfung bei jedem Start.
- **Oberfläche** auf Deutsch, Englisch und Türkisch; eine weitere Sprache ist eine JSON-Datei.

---

## Sicher aktualisieren

**Mit install.bat:** *Einstellungen → Allgemein → Nach Updates suchen …* fragt GitHub nach einer neuen Version; die Workbench schließt sich, und `install.bat` übernimmt. Oder lade die neue ZIP-Datei, entpacke sie und starte das `install.bat` darin: Es findet die installierte Workbench. Bevor der Installer etwas ändert, listet er die Pakete, die er aktualisiert oder zurücksetzt. Die Programmdateien der alten Version bleiben in `update-backup\`; scheitert das Update, holt *Alte Version wiederherstellen* sie zurück. `whisper_tool.ini` wird nie ersetzt.

Beim Start fragt die Workbench höchstens einmal am Tag bei GitHub nach einer neuen Version und nennt sie im Protokoll; *Einstellungen → Allgemein* schaltet das ab.

**Git-Klon:** Workbench schließen und `git pull` ausführen. `install.bat` überschreibt einen Klon nicht. Haben sich `requirements.txt` oder `constraints.txt` geändert, starte `install.bat` im Ordner; es passt die Pakete an.

**Python-Pakete von Hand:** Zuerst die Workbench schließen und den Ordner `venv` nach `venv-backup` kopieren. Zum Zurückholen wieder umbenennen; die Kopie funktioniert nur am ursprünglichen Pfad. Danach einen Probelauf machen, er installiert nichts:

```bash
venv\Scripts\python.exe -m pip install --dry-run -U whisperx
```

Steht in der Ausgabe unter „Would install“ `torch`, `torchaudio`, `torchvision`, `torchcodec` oder `ctranslate2`, abbrechen: Dieses Update würde Pakete der getesteten Kombination ersetzen.

---

## Deinstallation

Starte `uninstall.bat` im Ordner der Workbench oder *Einstellungen → Apps → WhisperX Subtitle Workbench → Deinstallieren*. Ein Fenster listet, was entfernt wird, jede Gruppe mit Häkchen und Größe: Python-Umgebung, Programmdateien, eigene Modelle, SRTs der letzten Übergaben, das Plugin und geladene Modelle.

`whisper_tool.ini`, `whisper_tool.ini.bak` und alle Dateien, die nicht zur Workbench gehören, bleiben, ebenso Python, ffmpeg und Treiber. Der Bericht nennt, was übrig ist; er wird als `uninstall_report.txt` gespeichert.

---

## Bedienung

| Du ziehst … | Die Workbench macht … | Ergebnis |
|---|---|---|
| eine Video- oder Audiodatei (`.mp4 .mkv .mov .mxf .mts .mp3 .wav .m4a .aif …`) | Transkription mit WhisperX | `<name>.srt` |
| eine Mediendatei mit `<name>.lyric.txt` daneben | Lyrics-Alignment: ein Untertitel pro Liedzeile, im Modus *Wort-für-Wort* einer pro Wort | `<name>.lyric.srt` |
| eine WhisperX-`.json` (gespeichert mit *JSON behalten*) | baut nur die Untertitel neu | `<name>.srt` |
| einen Ordner | alle Mediendateien darin | |
| die WAV eines DaVinci-Resolve-Jobs – das Plugin startet die Workbench damit | Transkription, dann **→ An DaVinci übergeben** | die Untertitel auf einer Untertitelspur in Resolve |

Du kannst Dateien auch auf die Desktop-Verknüpfung oder auf `Whisper_Tool.bat` ziehen. Sie starten nach einem Countdown; Dateien, die du ins Fenster ziehst, warten auf *Start*. Hältst du die Maus auf ein Bedienelement, erscheint eine Erklärung.

- **Start** verarbeitet die markierten Dateien. Ist nichts markiert, verarbeitet es alle Dateien, die noch nicht fertig sind. Ist alles fertig, verarbeitet es alle nochmal, z.B. mit anderem Layout. Neue Dateien heben die Markierung auf. Während eines Laufs sind die Optionen gesperrt, und der Rechner geht nicht in den Standby.
- **Eine vorhandene SRT**, die von der neuen abweicht, bleibt als `<name>.srt.<Datum-Zeit>.bak` erhalten. Ein Lauf ohne Text lässt sie unverändert. Ist der Ordner nicht beschreibbar, kommt die SRT in den Ordner der Workbench; das Protokoll nennt den Pfad.
- **Modi:**
  - *Satzweise* baut ganze Sätze innerhalb von *Zeichen* und *Zeilen*. Abkürzungen und Datumsangaben wie `Dr. Müller` oder `6. November` bleiben zusammen.
  - *Wort-für-Wort* ergibt einen Untertitel pro Wort, z.B. für Karaoke-Effekte.
  - *Raw* behält die WhisperX-Abschnitte und teilt sie nur an einer echten Pause.
- **Sprache:** *Automatisch* erkennt sie pro Datei anhand der ersten 30 Sekunden. Eine feste Sprache ist zuverlässiger; wähle sie, wenn die Aufnahme mit Musik oder einem Intro beginnt.
- **Prompt:** ein kurzer Hinweis an Whisper mit seltenen Namen in der gewünschten Schreibweise, in der Sprache des Audios. Er ist in der Vorgabe leer. Setze ihn nur, wenn Namen falsch geschrieben werden, denn mit einem Prompt kann Whisper ganze Sätze auslassen. Den Prompt je Sprache stellst du unter *Einstellungen → Sprachen* ein.
- **Lyrics-Datei:** eine Liedzeile pro Zeile, UTF-8. Zeilen nur aus eckigen Klammern wie `[Chorus]` werden ausgelassen. Aufnahmen über 20 Minuten laufen auf der Grafikkarte in Abschnitten von 30 Sekunden; prüfe danach die Zeiten.
- **Lücken-Check:** Dateien mit lauten Stellen ohne Text bekommen den Status „⚠ Lücken“. Das Protokoll listet die Stellen, und `<name>.luecken.srt` enthält sie als Untertitel. Lade sie in VLC oder Subtitle Edit als zweite Untertitelspur, um jede Stelle anzuspringen.
- **Score-Check** (*Einstellungen → Spracherkennung*): Jedes Wort hat einen Score von 0 bis 1, wie gut es zum Ton passt. Wörter unter der Schwelle (Empfehlung 0,40) stehen im Protokoll und in `<name>.unsicher.srt`. Namen und Fremdwörter liegen oft darunter, auch wenn sie richtig sind.
- **Danach herunterfahren** fährt den Rechner nach der letzten Datei herunter. Vorher zählt ein Fenster 60 Sekunden herunter. *Abbrechen*, das Entfernen des Häkchens oder eine neue Datei stoppt es. Nicht, solange ein Job aus DaVinci Resolve in der Liste ist.

---

## Transkripte vergleichen

Mit **Vergleichen …** in der Dateiliste testest du Modelle und Einstellungen. Nur der reine Text zählt; Zeitstempel und Zeilenumbrüche werden ignoriert.

![Vergleichsdialog](docs/images/compare-dialog.png)

| Dateien | Was du erfährst |
|---|---|
| **A + B** | Wo sich zwei Transkripte unterscheiden, z.B. zwei Modelle, Beams oder Prompts |
| **A + Referenz** | Alle Fehler von A. Die Referenz ist eine von Hand korrigierte SRT; 5–10 korrigierte Minuten reichen |
| **A + B + Referenz** | Wer bei jedem Unterschied recht hat, die Fehlerquote beider Dateien, die gemeinsamen Fehler und Vorschläge für Ersetzungen |

Die Farben sind überall gleich: **A blau, B violett, Referenz grün (richtig)**. *fehlt* markiert eine Stelle, an der in einer Datei nichts steht.

![Vergleichsbericht](docs/images/report-overview.png)

![Unterschiede mit Urteil](docs/images/report-differences.png)

Der Bericht enthält außerdem:
- **Zeit:** die typische Abweichung und Abschnitte, in denen mehrere Wörter am Stück mehr als 1 s daneben liegen. Ist die ganze Referenz um mehr als 5 Sekunden verschoben, z.B. durch den Start-Timecode, wird der Versatz abgezogen und genannt.
- **Fehler in beiden:** Fehler, die nur ein Prompt oder eine Ersetzung behebt.
- **Ersetzungs-Vorschläge:** `falsch = richtig`-Zeilen mit Kopierknopf, fertig für *Einstellungen → Sprachen → Ersetzungen*.
- **Nur Schreibweise:** Unterschiede bei Satzzeichen oder Groß-/Kleinschreibung, die nicht als Fehler zählen.
- **Volltext:** der ganze Text mit allen Abweichungen markiert.

**Anhören:** Gibst du das Video oder Audio mit an, ist jede Zeit im Bericht anklickbar und spielt ab 1,5 s vor der Stelle. Bei einem Video legt die Workbench neben den Bericht eine kleine Tonspur (`<Video>.mp4.vergleich.m4a`). Lass Bericht und Audiodatei zusammen.

Tipp: Stelle *Endung Rede* auf `.{model}.srt` (*Einstellungen → Audio & Ausgabe*). Dann schreibt jedes Modell seine eigene SRT.

Der Bericht folgt dem hellen oder dunklen Modus deines Systems:

![Dunkler Modus](docs/images/report-dark.png)

---

## DaVinci Resolve

Ein Plugin verbindet die Workbench mit **DaVinci Resolve Studio**: Resolve rendert den Ton der Timeline, die Workbench transkribiert ihn, und die Untertitel kommen auf eine **native Untertitelspur** zurück. Du korrigierst und gestaltest sie in Resolve.

### Plugin installieren

1. In der Workbench: *Einstellungen → DaVinci Resolve → Plugin installieren / aktualisieren*. Das schreibt `WhisperX_Subtitles.lua` nach `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\`.
2. In Resolve: *Workspace → Scripts → WhisperX_Subtitles*. Fehlt es dort, Resolve einmal neu starten.

Installiere das Plugin nach einem Update der Workbench, nach dem Verschieben ihres Ordners und nach einem Wechsel der Oberflächensprache neu. Ist das Plugin veraltet, fragt die Workbench beim Start.

![Einstellungen – DaVinci Resolve](docs/images/settings-resolve.png)

> Der Pfad der Workbench darf nur einfache ASCII-Zeichen enthalten, z.B. `C:\WhisperX-Subtitle-Workbench` – keine Umlaute. Unter Windows kann das Lua von Resolve keine Dateien unter anderen Pfaden öffnen; der Installer meldet das, statt zu installieren.

### Ablauf

1. **Plugin starten**, während die Timeline offen ist. In und Out setzen, wenn nur ein Teil transkribiert werden soll. Sprache, Modus und Layout wählen und **Transkribieren** drücken. Das Plugin merkt sich diese Auswahl; Prompt und Untertitel-Regeln kommen aus den Einstellungen der Workbench.
2. **Das Plugin rendert** die Hauptmischung der Timeline als WAV nach `resolve_temp\<Job>\` der Workbench. Danach sind Seite, Deliver-Einstellungen und In/Out-Marken wie vorher. Dann startet es die Workbench oder gibt den Job an das offene Fenster.
3. **Die Workbench transkribiert** den Job nach einem eigenen Countdown (*Einstellungen → DaVinci Resolve*, Vorgabe 10 Sekunden). Das Plugin-Fenster zeigt den Fortschritt. *Abbrechen* dort stoppt den Job auch in der Workbench.
4. **Untertitel prüfen** und **→ An DaVinci übergeben** drücken. Die SRT wird als `resolve_temp\<Timeline>_<SPRACHE>_<Datum-Uhrzeit>.srt` gespeichert; der Ordner behält die SRTs der letzten 10 Übergaben. In den Einstellungen kannst du automatisch übergeben lassen.
5. **Das Plugin importiert** die SRT in den Bin *WhisperX* und legt sie auf die erste leere Untertitelspur oder eine neue, z.B. mit dem Namen `WhisperX DE`. Nach einer Übernahme ohne Warnung schließt das Plugin-Fenster nach 10 Sekunden.
6. **Prüfspuren** helfen beim Korrigieren (*Einstellungen → DaVinci Resolve → Analyse*): **WhisperX Lücken** markiert laute Stellen ohne Text, **WhisperX zu schnell** Untertitel mit mehr als 17 Zeichen pro Sekunde, **WhisperX unsicher** die Wörter des Score-Checks. Eine Spur kommt nur dazu, wenn es etwas zu zeigen gibt. Lösche die Spuren danach.

![Ein DaVinci-Resolve-Job in der Workbench, bereit zur Übergabe](docs/images/resolve-job.png)

Schließt du die Workbench oder entfernst einen Job vor der Übergabe, fragt sie nach. Das Plugin nennt danach die Datei, mit der du fortsetzen kannst. Auch das Plugin fragt vor dem Schließen, solange ein Job wartet.

**SRT importieren …** im Plugin legt eine beliebige SRT auf eine Untertitelspur, z.B. eine Übersetzung oder eine korrigierte Datei. Die Sprache für den Spurnamen kommt aus dem Dateinamen (`…_EN.srt`), sonst fragt das Plugin nach.

Jeder Schritt steht unter *Workspace → Console* in Zeilen mit `[WhisperX]`.

### Lyrics aus der Timeline

Wähle im Plugin-Fenster als **Modus** **Lyrics – Liedzeilen** oder **Lyrics – Wort für Wort**. Die Workbench richtet dann die Liedtexte der Lieder im Bereich aus; gerendert wird nichts.

- Ein Clip zählt, wenn neben seiner Quelldatei `<name>.lyric.txt` liegt, z.B. `D:\Musik\Lied.wav` und `D:\Musik\Lied.lyric.txt`. Andere Clips, deaktivierte Clips und deaktivierte Audiospuren fallen weg.
- Die Workbench richtet die komplette Quelldatei aus. Ein gekürzter Clip, ein in Teile geschnittener Clip und In/Out bekommen deshalb die richtigen Zeiten. Dasselbe Lied an derselben Stelle auf zwei Spuren zählt einmal.
- Ein Clip mit geänderter Geschwindigkeit (z.B. 110 %) wird umgerechnet. Bei einer Speed-Ramp stimmen die Zeiten nicht.
- Es gelten die Regeln unter *Einstellungen → Untertitel → 3 · Lyrics*.
- Hat kein Clip im Bereich eine Lyrics-Datei, bricht der Job mit einem Fehler ab, der die geprüften Quelldateien nennt.

### Bekannte Grenzen

- Das Plugin braucht DaVinci Resolve **Studio**; die kostenlose Version sperrt Fenster und Dateizugriff für Scripts. Getestet mit 21.1.2, 21.2.0.5 und 21.2.0.6 unter Windows.
- In Resolve kann nur eine Untertitelspur aktiv sein. Nach dem Import ist es die neue Spur; eine gesperrte Spur wird übersprungen.
- Die Untertitel werden relativ zum Anfang der Timeline gesetzt. Das Plugin vergleicht die Lage des ersten Untertitels und meldet eine Abweichung.
- Halte vor *Transkribieren* die Wiedergabe an; Resolve kann hängen, wenn die Seite während der Wiedergabe wechselt. Der Import wartet, bis die Wiedergabe steht.
- Ist eine SRT in `resolve_temp\` als älteste der letzten 10 gelöscht, ist ihr Element im Media Pool offline. Die Untertitel auf der Timeline bleiben.
- Nach einem Update von Resolve prüfen die Scripts in `resolve/tools/`, wie es mit SRTs, Render-Einstellungen und Audio-Clips umgeht.

---

## Einstellungen

- **Hauptfenster:** Sprache, Modus, Layout, Audiofilter und Prompt. *Als Standard speichern* legt sie in der INI ab.
- **Einstellungen …** hat sieben Reiter. *Speichern* schreibt nur die geänderten Werte in `whisper_tool.ini`, legt vorher eine `.bak`-Sicherung an und lässt alle Kommentare stehen. Änderungen gelten ab dem nächsten Start, ohne das Fenster zu schließen.
- `whisper_tool.ini` kannst du auch von Hand bearbeiten. Jeder Wert ist kommentiert; die Vorlage ist `whisper_tool.example.ini`. Eine Zeile, die sich nicht lesen lässt, wird ausgelassen, und das Protokoll nennt ihre Nummer.

*Einstellungen → Untertitel* hat drei Teile: **1 · Aufteilen** – welche Wörter zusammen in einen Untertitel kommen, **2 · Pausen** – wie lange ein Untertitel stehen bleibt, **3 · Lyrics** – eigene Regeln für Liedzeilen.

![Einstellungen – Untertitel](docs/images/settings-subtitles.png)

---

## Sprache der Oberfläche und Übersetzungen

Oberfläche, Protokoll und Vergleichsbericht gibt es auf **Deutsch, Englisch und Türkisch**.

![Einstellungen – Allgemein](docs/images/settings-general.png)

*Einstellungen → Allgemein → Sprache der Oberfläche* stellt sie um. „wie Windows“ nimmt die Systemsprache, wenn es dafür eine Sprachdatei gibt, sonst Englisch. In der INI: `[System] ui_language = auto | en | de | tr`.

**Eine Sprache hinzufügen:**
1. `lang/en.json` nach `lang/<code>.json` kopieren, z.B. `lang/fr.json`.
2. Die Werte übersetzen und `"_meta" → "name"` setzen. Platzhalter wie `{n}` und `{path}` unverändert lassen.
3. Die Workbench neu starten. Die neue Sprache erscheint automatisch in der Liste.

Fehlende Einträge erscheinen auf Englisch. Pull Requests mit neuen Sprachen sind willkommen.

---

## Kommandozeile

Ohne Fenster, z.B. für eine geplante Aufgabe. Die Optionen kommen aus `[Menu]` der INI; Ordner sind erlaubt. Nach einem Fehler ist der Rückgabewert 1:

```bash
venv\Scripts\python.exe whisper_tool.py --nogui datei1.mp4 D:\Videos
```

Ein Vergleichsbericht ohne Fenster:

```bash
venv\Scripts\python.exe wt_compare.py A.srt B.srt referenz.srt --media video.mp4
```

```bash
venv\Scripts\python.exe wt_compare.py A.srt --ref referenz.srt --lang de
```

---

## Fehlersuche

| Problem | Lösung |
|---|---|
| `install.bat`: „Der Computer wurde durch Windows geschützt“ | *Weitere Informationen* → *Trotzdem ausführen*. Der Installer entfernt die Internet-Markierung von den Dateien; danach kommt die Warnung nicht wieder |
| Die Installation ist abgebrochen | `install.bat` erneut starten; es macht weiter. Einzelheiten stehen in `install.log` |
| Der Installer meldet Pakete, die neuer als getestet sind | *Anpassen (empfohlen)* setzt sie auf die getesteten Versionen zurück |
| Die Workbench startet nicht | Ein Meldungsfenster zeigt die Ursache. Derselbe Text steht in `whisper_tool_error.log` |
| Eine Zeile der Systemprüfung ist rot | Sie nennt das fehlende Teil und die betroffene Funktion. Siehe [Häufige Installationsfehler](#häufige-installationsfehler) |
| „torch ist eine Version ohne CUDA“ | torch kam von PyPI. `install.bat` starten: Es ersetzt torch durch die Version für deine Grafikkarte. Von Hand: Schritt 4 der manuellen Installation |
| Der Grafikspeicher reicht nicht | Andere Programme schließen oder den Batch senken (*Einstellungen → Whisper*) |
| Text fehlt | Den Lücken-Check ansehen. Den Prompt auf *keiner* stellen, dann den *Onset* senken oder *silero* testen (*Einstellungen → Spracherkennung*) |
| Falsche Wörter in den Untertiteln | Den Score-Check einschalten und die gemeldeten Stellen anhören. Wiederkehrende Fehler mit einer Ersetzung beheben (*Einstellungen → Sprachen*) |
| Der Score-Check markiert viele Namen, die richtig sind | Die Schwelle senken, z.B. auf 0,30 |
| Falsche Sprache für die ganze Datei | Die Sprache festlegen statt *Automatisch* |
| Prompt-Wörter tauchen in Stille oder Musik auf | Den Prompt kürzen oder für diese Datei *keiner* wählen |
| Das Plugin fehlt unter *Workspace → Scripts* | Resolve einmal neu starten; sonst das Plugin unter *Einstellungen → DaVinci Resolve* neu installieren |
| Das Plugin meldet, die Workbench sei nicht zu finden | Der Ordner der Workbench wurde verschoben: das Plugin neu installieren |
| Die Untertitel stehen in Resolve an der falschen Stelle | Die Ausgabe unter *Workspace → Console* schicken (Zeilen mit `[WhisperX]`) |
| Drag & Drop ins Fenster geht nicht | *Einstellungen → Allgemein → Drag & Drop → Aktivieren …*, dann das Fenster neu starten. Auf die Desktop-Verknüpfung ziehen geht immer |

---

## Voraussetzungen und Abhängigkeiten

`install.bat` erledigt alles in diesem Kapitel. Du brauchst es für die manuelle Installation und für Änderungen an den Paketen.

### Was du brauchst

| Was | Getestet mit | Hinweis |
|---|---|---|
| Windows | Windows 10/11, 64 Bit | Windows auf Arm wird nicht unterstützt |
| NVIDIA-Grafikkarte | RTX 5080 (16 GB) | 8 GB oder mehr empfohlen für `large-v3`. GTX 10xx und älter brauchen einen anderen PyTorch-Build (Schritt 4). Mit der CPU geht es, aber sehr langsam |
| NVIDIA-Treiber | R570 oder neuer | Nur der Treiber; das CUDA-Toolkit ist nicht nötig |
| Python | **3.13** (erlaubt: 3.10–3.13) | Von python.org, mit „tcl/tk and IDLE“ (Tkinter). WhisperX 3.8 läuft nicht mit 3.14 |
| ffmpeg | 6.x bis 9.x | Eigenes Programm, z.B. `winget install Gyan.FFmpeg` |
| Internet | – | Zum Laden der Modelle, beim ersten Einsatz jedes Modells und jeder Sprache: Whisper (~3 GB), ein Alignment-Modell je Sprache, MMS_FA für Lyrics (~1,2 GB) |

Ein Hugging-Face-Token ist nicht nötig.

### Die getestete Paket-Kombination

Die Pakete verlangen genaue Versionen voneinander. `constraints.txt` enthält die vollständige Liste.

| Paket | Version | Hängt ab von |
|---|---|---|
| `torch` | **2.8.0+cu128** | Vom PyTorch-Index; PyPI hat für Windows nur eine CPU-Version |
| `torchaudio`, `torchvision` | **2.8.0+cu128**, 0.23.0 | Derselbe Build wie torch |
| `torchcodec` | 0.7.0 | WhisperX verlangt `<0.8`, pyannote-audio `≥0.7` |
| `whisperx` | **3.8.6** | Verlangt `torch~=2.8.0` |
| `faster-whisper`, `ctranslate2` | 1.2.1, 4.8.5 | ctranslate2 nutzt ab 4.5 das cuDNN 9 von torch 2.8 |
| `pyannote-audio` | 4.0.7 | Spracherkennung (VAD) |
| `numpy` | ≥ 2.1 | Pakete mit `numpy<2` brauchen ein anderes venv |
| `uroman` | 1.3.1.1 | Nur für Lyrics |
| `tkinterdnd2` | 0.7.0, optional | Drag & Drop ins Fenster |

### Häufige Installationsfehler

| Zeichen | Abhilfe |
|---|---|
| Systemprüfung: „torch ist eine Version ohne CUDA“ | Ein anderes Paket hat torch von PyPI geholt. torch vom PyTorch-Index installieren (Schritt 4) |
| `DLL load failed`, `WinError 127` in torchaudio | torch und torchaudio haben verschiedene Versionen: beide zusammen neu installieren (Schritt 4) |
| `Could not locate cudnn_ops_infer64_8.dll` | ctranslate2 ist älter als 4.5: 4.8.5 installieren |
| `no kernel image is available for execution on the device` | Falscher Build für die Grafikkarte: RTX 50xx braucht `cu128`, GTX 10xx und älter `cu126` (Schritt 4) |
| Verschiedene Fehler nach der Installation eines anderen KI-Programms | Anderen Programmen ein eigenes venv geben |
| „Tkinter fehlt“ | Python-Installer → Modify → „tcl/tk and IDLE“ |

### Manuelle Installation

Alle Befehle sind für `cmd.exe`. Jeder Ordner geht, solange `venv` **darin** liegt.

**1. Python 3.13 installieren** von [python.org](https://www.python.org/downloads/windows/) (*Windows installer (64-bit)*). „tcl/tk and IDLE“ angehakt lassen. „Add python.exe to PATH“ ist nicht nötig.

**2. ffmpeg installieren**, danach ein **neues** `cmd`-Fenster öffnen:

```bash
winget install Gyan.FFmpeg
```

Ein entpackter Build geht auch: seine `ffmpeg.exe` unter *Einstellungen → Audio & Ausgabe* eintragen.

**3. Die Workbench holen**, mit git oder als ZIP, entpackt in diesen Ordner:

```bash
git clone https://github.com/fardem/WhisperX-Subtitle-Workbench C:\WhisperX-Subtitle-Workbench
```

**4. venv anlegen und PyTorch mit CUDA installieren.** Dieser Schritt kommt vor allen anderen Paketen. `nvidia-smi` zeigt die Treiberversion; sie sollte 570 oder höher sein:

```bash
nvidia-smi
```

```bash
cd /d C:\WhisperX-Subtitle-Workbench
```

```bash
py -3.13 -m venv venv
```

```bash
venv\Scripts\python.exe -m pip install --upgrade pip
```

```bash
venv\Scripts\python.exe -m pip install torch==2.8.0 torchaudio==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cu128
```

> Für GTX 10xx, GTX 9xx und Titan V am Ende des Befehls `cu126` statt `cu128` schreiben und *Einstellungen → Whisper → Genauigkeit* auf `int8` oder `float32` stellen. Getestet ist nur `cu128` auf einer RTX 5080.

**5. WhisperX und den Rest installieren**, mit den getesteten Versionen:

```bash
venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints.txt
```

**6. Die Installation prüfen.** Erwartet wird `2.8.0+cu128 12.8 True` (mit `cu126`: `2.8.0+cu126 12.6 True`), und `pip check` findet keine Konflikte:

```bash
venv\Scripts\python.exe -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
```

```bash
venv\Scripts\python.exe -m pip check
```

**7. Optional: Drag & Drop ins Fenster**, geht auch später unter *Einstellungen → Allgemein*:

```bash
venv\Scripts\python.exe -m pip install --no-deps tkinterdnd2==0.7.0
```

**8. Starten:** `Whisper_Tool.bat`. Der erste Start legt `whisper_tool.ini` an und führt die Systemprüfung durch. Für eine Desktop-Verknüpfung: Rechtsklick auf `Whisper_Tool.bat` → *Verknüpfung erstellen*.

### Ein vorhandenes WhisperX-venv benutzen

Kopiere die Dateien dieses Repositorys in den Ordner, in dem das `venv` liegt, z.B. `C:\WhisperX`, nicht in einen Unterordner. Es wird nichts installiert.

> **In diesem venv kein `pip install` ausführen, vor allem nicht `requirements.txt`.** Ist dort ein anderes torch als 2.8.x installiert, ersetzt pip es durch die CPU-Version von PyPI, und dein vorhandenes WhisperX läuft nicht mehr. Meldet die Systemprüfung WhisperX als zu alt, installiere die Workbench in einen neuen Ordner mit eigenem venv.

---

## Aufbau des Projekts

| Datei | Aufgabe |
|---|---|
| `Whisper_Tool.bat` | Starter: doppelklicken oder Dateien darauf ziehen |
| `install.bat`, `uninstall.bat` | Installation, Reparatur, Update und Deinstallation |
| `whisper_tool.ini` | Deine Einstellungen, angelegt aus `whisper_tool.example.ini` |
| `whisper_tool.py` | Oberfläche, Einstellungen, Konsolenmodus |
| `wt_core.py` | Transkription, Lyrics-Alignment, Untertitel-Regeln, Checks |
| `wt_compare.py` | Vergleich und HTML-Bericht |
| `wt_resolve.py`, `resolve/WhisperX_Subtitles.lua` | Anbindung an DaVinci Resolve und das Plugin |
| `resolve/tools/` | Testscripts für neue Versionen von Resolve |
| `wt_i18n.py`, `lang/*.json` | Texte in allen Sprachen |
| `wt_setup.py`, `wt_setup_ui.py` | Installer: Logik und Fenster |
| `wt_version.py`, `wt_files.txt` | Versionsnummer, Liste der Programmdateien |
| `requirements.txt`, `constraints.txt` | Getestete Paketversionen |
| `tests/`, `tools/`, `CLAUDE.md` | Tests (pytest; die Tests des Plugins brauchen `lupa`), Hilfsscripts, Regeln für Texte und Kommentare |
| `resolve_temp/`, `update-backup/`, `install.log` | Entstehen im Betrieb: DaVinci-Jobs, alte Version nach einem Update, Protokoll des Installers |

---

## Lizenz und Danksagung

[MIT-Lizenz](LICENSE) © 2026 fardem

Die Workbench baut auf der Arbeit anderer auf:
- [WhisperX](https://github.com/m-bain/whisperX)
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) und [CTranslate2](https://github.com/OpenNMT/CTranslate2)
- [OpenAI Whisper](https://github.com/openai/whisper)
- [pyannote.audio](https://github.com/pyannote/pyannote-audio)
- [PyTorch / torchaudio](https://pytorch.org/), einschließlich der Forced-Alignment-Pipeline MMS_FA
- [uroman](https://github.com/isi-nlp/uroman)
- [AutoSubs](https://github.com/tmoroney/auto-subs) (MIT) – sein Audio-Export aus Resolve war das Vorbild für den Render-Teil des Plugins (eigener Code)
- [FFmpeg](https://ffmpeg.org/)

Für diese Pakete gelten ihre eigenen Lizenzen. Die Bildschirmfotos zeigen erfundene Demo-Inhalte.
