# WhisperX Subtitle Workbench

**English** · [Deutsch](README.de.md) · [Türkçe](README.tr.md)

**Version 0.10.0** · [Changelog](CHANGELOG.md)

A Windows program for **subtitles from speeches** (WhisperX), **lyrics aligned to songs** (MMS_FA) and **comparing transcripts word by word** – with a **plugin for DaVinci Resolve** and a user interface in English, German and Turkish.

![Main window](docs/images/main-window.png)

You drop video or audio files into the window, and the Workbench creates `.srt` subtitles. Its rules avoid single words at the end of a sentence, articles at a line end and subtitles that are too long. A gap check finds loud passages without text, a score check finds words that fit the audio badly. The comparison report shows which model or setting recognizes better.

---

## Contents

- [Installation (Windows)](#installation-windows)
- [Features](#features)
- [Updating safely](#updating-safely)
- [Uninstalling](#uninstalling)
- [Usage](#usage)
- [Comparing transcripts](#comparing-transcripts)
- [DaVinci Resolve](#davinci-resolve)
- [Settings](#settings)
- [Interface language and translations](#interface-language-and-translations)
- [Command line](#command-line)
- [Troubleshooting](#troubleshooting)
- [Requirements and dependencies](#requirements-and-dependencies)
- [Project structure](#project-structure)
- [License and credits](#license-and-credits)

---

## Installation (Windows)

1. **Download** [WhisperX-Subtitle-Workbench.zip](https://github.com/fardem/WhisperX-Subtitle-Workbench/releases/latest/download/WhisperX-Subtitle-Workbench.zip) (the newest release).
2. **Extract it:** right-click the ZIP file → *Extract All*. A double-click only opens the ZIP file; `install.bat` does not run from there.
3. **Double-click `install.bat`** in the extracted folder. Windows may warn because the file comes from the internet: *More info* → *Run anyway*.
4. If Python is missing, the black window asks whether to install Python 3.13 with winget: answer `Y`. No administrator rights are needed.
5. The installer window lists what it found and what it will do. It changes nothing before you press the blue button.

![Installer](docs/images/installer.png)

The installer:
- installs into `C:\WhisperX-Subtitle-Workbench` (*Change …* chooses another folder). A folder that already holds a Workbench with `venv` is repaired where it is.
- installs ffmpeg and, if needed, the Microsoft Visual C++ Runtime with winget, each after a tick in the list.
- chooses the PyTorch version for the graphics card: `cu128` for RTX 20xx–50xx and GTX 16xx, `cu126` for GTX 9xx/10xx and Titan V, the CPU version without an NVIDIA card. For `cu126` it sets *Precision* to `int8`, for the CPU version *Device* to `cpu` – only where the default value still stands.
- installs the tested package versions of `constraints.txt`.
- creates shortcuts on the desktop and in the start menu, downloads the Whisper model and installs the plugin for DaVinci Resolve – each after a tick.

After an installation into another folder, the extracted folder is not needed any more. If the installation stops, start `install.bat` again: it continues. Details are in `install.log`.

For an installation without `install.bat` see [Manual installation](#manual-installation).

---

## Features

- **Speech → SRT** with WhisperX, with the start and end of every word.
- **Three modes:** *Sentences*, *Word by word* and *Raw* (the WhisperX segments).
- **Flickerfree:** the subtitle track in DaVinci Resolve has no empty frames in short pauses.
- **Per language:** own prompt, filler words, replacements, abbreviations and, if you like, an own model.
- **Lyrics:** aligns an existing song text to the audio, per line or per word.
- **JSON → SRT:** builds the subtitles again with another layout, without a new transcription.
- **Gap check:** lists loud passages without text.
- **Score check:** lists words that were probably misrecognized.
- **Comparison report** (HTML) of two transcripts and a reference, with playable passages.
- **DaVinci Resolve:** transcribes the timeline and puts the subtitles onto a subtitle track.
- **Installation, update and removal** with a double-click, and a system check at every start.
- **Interface** in English, German and Turkish; another language is one JSON file.

---

## Updating safely

**With install.bat:** *Settings → General → Check for updates …* asks GitHub for a new version; the Workbench closes and `install.bat` takes over. Or download the new ZIP file, extract it and start its `install.bat`: it finds the installed Workbench. Before the installer changes anything, it lists the packages it updates or sets back. The program files of the old version stay in `update-backup\`; if the update fails, *Restore the old version* brings them back. `whisper_tool.ini` is never replaced.

At the start the Workbench asks GitHub at most once a day for a new version and names it in the log; *Settings → General* switches this off.

**Git clone:** close the Workbench and run `git pull`. `install.bat` does not overwrite a clone. After changes to `requirements.txt` or `constraints.txt`, start `install.bat` in the folder; it adjusts the packages.

**Python packages by hand:** close the Workbench and copy the folder `venv` to `venv-backup` first. To restore it, rename it back; it only works at its original path. Then do a dry run, which installs nothing:

```bash
venv\Scripts\python.exe -m pip install --dry-run -U whisperx
```

If the output lists `torch`, `torchaudio`, `torchvision`, `torchcodec` or `ctranslate2` under “Would install”, stop: that update would replace packages of the tested combination.

---

## Uninstalling

Start `uninstall.bat` in the folder of the Workbench, or *Settings → Apps → WhisperX Subtitle Workbench → Uninstall*. A window lists what it removes, each group with a tick and its size: Python environment, program files, own models, SRTs of the last hand-overs, the plugin and downloaded models.

`whisper_tool.ini`, `whisper_tool.ini.bak` and all files that do not belong to the Workbench stay, as do Python, ffmpeg and drivers. The report names what is left; it is saved as `uninstall_report.txt`.

---

## Usage

| You drop … | The Workbench does … | Result |
|---|---|---|
| a video or audio file (`.mp4 .mkv .mov .mxf .mts .mp3 .wav .m4a .aif …`) | transcription with WhisperX | `<name>.srt` |
| a media file with `<name>.lyric.txt` next to it | lyrics alignment: one subtitle per song line, with mode *Word by word* one per word | `<name>.lyric.srt` |
| a WhisperX `.json` (saved with *Keep JSON*) | rebuilds the subtitles only | `<name>.srt` |
| a folder | all media files in it | |
| the WAV of a DaVinci Resolve job – the plugin starts the Workbench with it | transcription, then **→ Hand over to DaVinci** | the subtitles on a subtitle track in Resolve |

You can also drop files onto the desktop shortcut or onto `Whisper_Tool.bat`. They start after a countdown; files that you drop into the window wait for *Start*. Hover over any control to get an explanation.

- **Start** processes the selected files. If nothing is selected, it processes all files that are not done yet. If everything is done, it processes all files again, e.g. with another layout. New files clear the selection. The options are locked during a run, and the PC does not go to standby.
- **An existing SRT** that differs from the new one is kept as `<name>.srt.<date-time>.bak`. A run without text leaves it as it is. If the folder cannot be written, the SRT goes into the folder of the Workbench; the log names the path.
- **Modes:**
  - *Sentences* builds full sentences within *Chars* and *Lines*. Abbreviations and dates like `Dr. Smith` stay together.
  - *Word by word* gives one subtitle per word, e.g. for karaoke effects.
  - *Raw* keeps the WhisperX segments and splits them only at a real pause.
- **Language:** *Automatic* detects it per file from the first 30 seconds. A fixed language is more reliable; choose it when the recording starts with music or an intro.
- **Prompt:** a short hint to Whisper with rare names in the spelling you want, in the language of the audio. It is empty by default. Set one only if names come out wrong, because with a prompt Whisper may leave out whole sentences. The prompt per language is under *Settings → Languages*.
- **Lyrics file:** one song line per line, UTF-8. Lines of square brackets only, like `[Chorus]`, are left out. Recordings over 20 minutes run in sections of 30 seconds on the graphics card; check the times afterwards.
- **Gap check:** files with loud passages without text get the status “⚠ gaps”. The log lists the passages, and `<name>.gaps.srt` holds them as subtitles. Load it as a second subtitle track in VLC or Subtitle Edit to jump to each one.
- **Score check** (*Settings → Speech detection*): every word has a score from 0 to 1 for how well it fits the audio. Words below the threshold (recommended 0.40) are listed in the log and in `<name>.unsure.srt`. Names and foreign words are often below it, even when they are right.
- **Shut down when done** shuts the PC down after the last file. A window counts down 60 seconds first. *Cancel*, removing the tick or adding a file stops it. Not while a job from DaVinci Resolve is in the list.

---

## Comparing transcripts

Use **Compare …** in the file list to test models and settings. Only the plain text counts; timestamps and line breaks are ignored.

![Compare dialog](docs/images/compare-dialog.png)

| Files | What you learn |
|---|---|
| **A + B** | Where two transcripts differ, e.g. two models, beams or prompts |
| **A + reference** | All errors of A. The reference is an SRT you corrected by hand; 5–10 corrected minutes are enough |
| **A + B + reference** | Who is right at every difference, the error rate of both files, the errors both share, and suggested replacements |

The colors are the same everywhere: **A blue, B purple, reference green (correct)**. *missing* marks a spot where a file has nothing.

![Comparison report](docs/images/report-overview.png)

![Differences with verdicts](docs/images/report-differences.png)

The report also contains:
- **Timing:** the typical deviation, and passages where several words in a row are more than 1 s off. If the whole reference is shifted by more than 5 seconds, e.g. by the start timecode, the shift is subtracted and named.
- **Errors in both:** errors that only a prompt or a replacement can fix.
- **Suggested replacements:** `wrong = right` lines with a copy button, ready for *Settings → Languages → Replacements*.
- **Spelling only:** differences in punctuation or upper/lower case, which do not count as errors.
- **Full text:** the whole text with all deviations marked.

**Listen:** if you add the video or audio, every time in the report is clickable and plays from 1.5 s before the passage. For a video the Workbench creates a small audio track next to the report (`<video>.mp4.compare.m4a`). Keep the report and the audio file together.

Tip: set *Speech suffix* to `.{model}.srt` (*Settings → Audio & output*). Then every model writes its own SRT.

The report follows the light or dark mode of your system:

![Dark mode](docs/images/report-dark.png)

---

## DaVinci Resolve

A plugin connects the Workbench with **DaVinci Resolve Studio**: Resolve renders the audio of the timeline, the Workbench transcribes it, and the subtitles come back onto a **native subtitle track**. You correct and style them in Resolve.

### Installing the plugin

1. In the Workbench: *Settings → DaVinci Resolve → Install / update plugin*. This writes `WhisperX_Subtitles.lua` to `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\`.
2. In Resolve: *Workspace → Scripts → WhisperX_Subtitles*. If it is not listed, restart Resolve once.

Install the plugin again after an update of the Workbench, after moving its folder and after changing the interface language. If the plugin is outdated, the Workbench asks at the start.

![Settings – DaVinci Resolve](docs/images/settings-resolve.png)

> The path of the Workbench may only contain plain ASCII characters, e.g. `C:\WhisperX-Subtitle-Workbench` – no umlauts. On Windows, Resolve's Lua cannot open files under other paths; the installer says so instead of installing.

### Workflow

1. **Start the plugin** with the timeline open. Set In and Out if only a part should be transcribed. Choose language, mode and layout and press **Transcribe**. The plugin remembers these choices; prompt and subtitle rules come from the settings of the Workbench.
2. **The plugin renders** the main mix of the timeline as WAV into `resolve_temp\<job>\` of the Workbench. Afterwards the page, the Deliver settings and the In/Out marks are as before. Then it starts the Workbench or hands the job to the open window.
3. **The Workbench transcribes** the job after its own countdown (*Settings → DaVinci Resolve*, 10 seconds by default). The plugin window shows the progress. *Cancel* there also stops the job in the Workbench.
4. **Check the subtitles** and press **→ Hand over to DaVinci**. The SRT is saved as `resolve_temp\<Timeline>_<LANG>_<date-time>.srt`; the folder keeps the SRTs of the last 10 hand-overs. In the settings you can let the Workbench hand over by itself.
5. **The plugin imports** the SRT into the bin *WhisperX* and puts it onto the first empty subtitle track or a new one, named e.g. `WhisperX DE`. After an import without a warning the plugin window closes after 10 seconds.
6. **Check tracks** help with corrections (*Settings → DaVinci Resolve → Analysis*): **WhisperX gaps** marks loud passages without text, **WhisperX too fast** subtitles with more than 17 characters per second, **WhisperX unsure** the words of the score check. A track is only added when there is something to show. Delete the tracks afterwards.

![A DaVinci Resolve job in the Workbench, ready to hand over](docs/images/resolve-job.png)

If you close the Workbench or remove a job before the hand-over, it asks first. The plugin then names the file with which you can continue. The plugin also asks before it closes while a job waits.

**Import SRT …** in the plugin puts any SRT onto a subtitle track, e.g. a translation or a corrected file. The language for the track name comes from the file name (`…_EN.srt`), otherwise the plugin asks.

Every step is logged under *Workspace → Console* in lines starting with `[WhisperX]`.

### Lyrics from the timeline

Choose **Lyrics – song lines** or **Lyrics – word by word** as **Mode** in the plugin window. The Workbench then aligns the lyrics of the songs in the range; nothing is rendered.

- A clip counts if `<name>.lyric.txt` lies next to its source file, e.g. `D:\Music\Song.wav` and `D:\Music\Song.lyric.txt`. Other clips, disabled clips and disabled audio tracks are left out.
- The Workbench aligns the complete source file. A trimmed clip, a clip split into parts and In/Out therefore get the right times. The same song at the same place on two tracks counts once.
- A clip with another speed (e.g. 110 %) is converted. With a speed ramp the times do not fit.
- The rules under *Settings → Subtitles → 3 · Lyrics* apply.
- If no clip of the range has a lyrics file, the job stops with an error that lists the checked source files.

### Known limits

- The plugin needs DaVinci Resolve **Studio**; the free edition blocks windows and file access for scripts. Tested with 21.1.2, 21.2.0.5 and 21.2.0.6 on Windows.
- Only one subtitle track can be active in Resolve. After the import it is the new track; a locked track is skipped.
- The subtitles are placed relative to the start of the timeline. The plugin compares the position of the first subtitle and reports a difference.
- Stop the playback before *Transcribe*; Resolve can hang when the page changes during playback. The import waits until the playback stops.
- When an SRT in `resolve_temp\` is deleted as the oldest of the last 10, its item in the media pool is offline. The subtitles on the timeline stay.
- After an update of Resolve, the scripts in `resolve/tools/` check how it handles SRTs, render settings and audio clips.

---

## Settings

- **Main window:** language, mode, layout, audio filter and prompt. *Save as default* stores them in the INI.
- **Settings …** has seven tabs. *Save* writes only the changed values to `whisper_tool.ini`, creates a `.bak` backup first and keeps all comments. Changes apply from the next start on, without closing the window.
- `whisper_tool.ini` can also be edited by hand. Every value is commented; the template is `whisper_tool.example.ini`. A line that cannot be read is left out, and the log names its number.

*Settings → Subtitles* has three parts: **1 · Splitting** – which words go together into one subtitle, **2 · Pauses** – how long a subtitle stays on screen, **3 · Lyrics** – separate rules for song lines.

![Settings – Subtitles](docs/images/settings-subtitles.png)

---

## Interface language and translations

The interface, the log and the comparison report are available in **English, German and Turkish**.

![Settings – General](docs/images/settings-general.png)

*Settings → General → Interface language* changes it. “like Windows” uses the system language if there is a language file for it, otherwise English. In the INI: `[System] ui_language = auto | en | de | tr`.

**Adding a language:**
1. Copy `lang/en.json` to `lang/<code>.json`, for example `lang/fr.json`.
2. Translate the values and set `"_meta" → "name"`. Keep placeholders like `{n}` and `{path}` unchanged.
3. Restart the Workbench. The new language appears in the list automatically.

Missing entries fall back to English. Pull requests with new languages are welcome.

---

## Command line

Without a window, e.g. from a scheduled task. The options come from `[Menu]` in the INI; folders are allowed. After an error the exit code is 1:

```bash
venv\Scripts\python.exe whisper_tool.py --nogui file1.mp4 D:\Videos
```

A comparison report without the window:

```bash
venv\Scripts\python.exe wt_compare.py A.srt B.srt reference.srt --media video.mp4
```

```bash
venv\Scripts\python.exe wt_compare.py A.srt --ref reference.srt --lang de
```

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `install.bat`: “Windows protected your PC” | *More info* → *Run anyway*. The installer removes the internet mark from the files; afterwards the warning does not come back |
| The installation stopped | Start `install.bat` again; it continues. Details are in `install.log` |
| The installer reports packages that are newer than tested | *Adjust (recommended)* sets them back to the tested versions |
| The Workbench does not start | A message box shows the reason. The same text is in `whisper_tool_error.log` |
| A line of the system check is red | It names the missing part and the feature it affects. See [Common installation errors](#common-installation-errors) |
| “torch is a build without CUDA” | torch came from PyPI. Start `install.bat`: it replaces torch with the version for your graphics card. By hand: step 4 of the manual installation |
| Graphics memory is not sufficient | Close other programs or lower the batch (*Settings → Whisper*) |
| Text is missing | Look at the gap check. Set the prompt to *none*, then lower the *Onset* or try *silero* (*Settings → Speech detection*) |
| Wrong words in the subtitles | Switch on the score check and listen to the places it lists. Fix recurring ones with a replacement (*Settings → Languages*) |
| The score check marks many names that are right | Lower the threshold, e.g. to 0.30 |
| Wrong language for the whole file | Set the language instead of *Automatic* |
| Words from the prompt appear in silence or music | Shorten the prompt or choose *none* for this file |
| The plugin is not listed under *Workspace → Scripts* | Restart Resolve once; otherwise install the plugin again under *Settings → DaVinci Resolve* |
| The plugin says the Workbench is not found | The folder of the Workbench was moved: install the plugin again |
| The subtitles are at the wrong position in Resolve | Send the output of *Workspace → Console* (lines starting with `[WhisperX]`) |
| Drag & drop into the window does not work | *Settings → General → Drag & drop → Enable …*, then restart the window. Dropping onto the desktop shortcut always works |

---

## Requirements and dependencies

`install.bat` takes care of everything in this chapter. You need it for the manual installation and for changes to the packages.

### What you need

| What | Tested with | Notes |
|---|---|---|
| Windows | Windows 10/11, 64-bit | Windows on Arm is not supported |
| NVIDIA graphics card | RTX 5080 (16 GB) | 8 GB or more recommended for `large-v3`. GTX 10xx and older need another PyTorch build (step 4). The CPU works, but is very slow |
| NVIDIA driver | R570 or newer | Only the driver; the CUDA toolkit is not needed |
| Python | **3.13** (3.10–3.13 allowed) | From python.org, with “tcl/tk and IDLE” (Tkinter). WhisperX 3.8 does not run with 3.14 |
| ffmpeg | 6.x to 9.x | A separate program, e.g. `winget install Gyan.FFmpeg` |
| Internet | – | For downloading the models, at the first use of each model and language: Whisper (~3 GB), one alignment model per language, MMS_FA for lyrics (~1.2 GB) |

No Hugging Face token is needed.

### The tested package set

The packages require exact versions of each other. `constraints.txt` holds the complete list.

| Package | Version | Depends on |
|---|---|---|
| `torch` | **2.8.0+cu128** | From the PyTorch index; PyPI has only a CPU build for Windows |
| `torchaudio`, `torchvision` | **2.8.0+cu128**, 0.23.0 | The same build as torch |
| `torchcodec` | 0.7.0 | WhisperX requires `<0.8`, pyannote-audio `≥0.7` |
| `whisperx` | **3.8.6** | Requires `torch~=2.8.0` |
| `faster-whisper`, `ctranslate2` | 1.2.1, 4.8.5 | ctranslate2 from 4.5 on uses the cuDNN 9 of torch 2.8 |
| `pyannote-audio` | 4.0.7 | Speech detection (VAD) |
| `numpy` | ≥ 2.1 | Packages with `numpy<2` need another venv |
| `uroman` | 1.3.1.1 | Lyrics only |
| `tkinterdnd2` | 0.7.0, optional | Drag & drop into the window |

### Common installation errors

| Symptom | Fix |
|---|---|
| System check: “torch is a build without CUDA” | Another package pulled torch from PyPI. Install torch from the PyTorch index (step 4) |
| `DLL load failed`, `WinError 127` in torchaudio | torch and torchaudio have different versions: reinstall both together (step 4) |
| `Could not locate cudnn_ops_infer64_8.dll` | ctranslate2 is older than 4.5: install 4.8.5 |
| `no kernel image is available for execution on the device` | Wrong build for the graphics card: RTX 50xx needs `cu128`, GTX 10xx and older `cu126` (step 4) |
| Various errors after installing another AI program | Give other programs their own venv |
| “Tkinter is missing” | Python installer → Modify → “tcl/tk and IDLE” |

### Manual installation

All commands are for `cmd.exe`. You can use any folder, as long as `venv` sits **inside** it.

**1. Install Python 3.13** from [python.org](https://www.python.org/downloads/windows/) (*Windows installer (64-bit)*). Keep “tcl/tk and IDLE” ticked. “Add python.exe to PATH” is not needed.

**2. Install ffmpeg**, then open a **new** `cmd` window:

```bash
winget install Gyan.FFmpeg
```

An unzipped build works, too: enter its `ffmpeg.exe` under *Settings → Audio & output*.

**3. Get the Workbench** with git, or download the ZIP and extract it into this folder:

```bash
git clone https://github.com/fardem/WhisperX-Subtitle-Workbench C:\WhisperX-Subtitle-Workbench
```

**4. Create the venv and install PyTorch with CUDA**. This step comes before all other packages. `nvidia-smi` shows the driver version; it should be 570 or higher:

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

> For GTX 10xx, GTX 9xx and Titan V use `cu126` instead of `cu128` at the end of the command, and set *Settings → Whisper → Precision* to `int8` or `float32`. Only `cu128` on an RTX 5080 is tested.

**5. Install WhisperX and the rest** with the tested versions:

```bash
venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints.txt
```

**6. Check the installation.** The expected output is `2.8.0+cu128 12.8 True` (with `cu126`: `2.8.0+cu126 12.6 True`), and `pip check` finds no conflicts:

```bash
venv\Scripts\python.exe -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
```

```bash
venv\Scripts\python.exe -m pip check
```

**7. Optional: drag & drop into the window**, also possible later under *Settings → General*:

```bash
venv\Scripts\python.exe -m pip install --no-deps tkinterdnd2==0.7.0
```

**8. Start** `Whisper_Tool.bat`. The first start creates `whisper_tool.ini` and runs the system check. For a desktop shortcut, right-click `Whisper_Tool.bat` → *Create shortcut*.

### Using an existing WhisperX venv

Copy the files of this repository into the folder that holds the `venv`, e.g. `C:\WhisperX`, not into a subfolder. Nothing gets installed.

> **Do not run `pip install` in that venv, and especially not `requirements.txt`.** If its torch is not 2.8.x, pip replaces it with the CPU build from PyPI, and your existing WhisperX stops working. If the system check reports WhisperX as too old, install the Workbench into a new folder with its own venv.

---

## Project structure

| File | Purpose |
|---|---|
| `Whisper_Tool.bat` | Starter: double-click it or drop files onto it |
| `install.bat`, `uninstall.bat` | Installation, repair, update and removal |
| `whisper_tool.ini` | Your settings, created from `whisper_tool.example.ini` |
| `whisper_tool.py` | User interface, settings, console mode |
| `wt_core.py` | Transcription, lyrics alignment, subtitle rules, checks |
| `wt_compare.py` | Comparison and HTML report |
| `wt_resolve.py`, `resolve/WhisperX_Subtitles.lua` | Connection to DaVinci Resolve and the plugin |
| `resolve/tools/` | Test scripts for new versions of Resolve |
| `wt_i18n.py`, `lang/*.json` | Texts in all languages |
| `wt_setup.py`, `wt_setup_ui.py` | Installer: logic and window |
| `wt_version.py`, `wt_files.txt` | Version number, list of the program files |
| `requirements.txt`, `constraints.txt` | Tested package versions |
| `tests/`, `tools/`, `CLAUDE.md` | Tests (pytest; the plugin tests need `lupa`), helper scripts, rules for texts and comments |
| `resolve_temp/`, `update-backup/`, `install.log` | Created at run time: DaVinci jobs, old version after an update, log of the installer |

---

## License and credits

[MIT License](LICENSE) © 2026 fardem

The Workbench builds on the work of others:
- [WhisperX](https://github.com/m-bain/whisperX)
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) and [CTranslate2](https://github.com/OpenNMT/CTranslate2)
- [OpenAI Whisper](https://github.com/openai/whisper)
- [pyannote.audio](https://github.com/pyannote/pyannote-audio)
- [PyTorch / torchaudio](https://pytorch.org/), including the MMS_FA forced-alignment pipeline
- [uroman](https://github.com/isi-nlp/uroman)
- [AutoSubs](https://github.com/tmoroney/auto-subs) (MIT) – its audio export from Resolve was the model for the render part of the plugin (own code)
- [FFmpeg](https://ffmpeg.org/)

Their licenses apply to those packages. The screenshots use made-up demo content.
