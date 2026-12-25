# Changelog

All notable changes to WhisperX Subtitle Workbench. Versioning follows [Semantic Versioning](https://semver.org): MAJOR.MINOR.PATCH.

## [0.10.0] – 2026-12-25

**Updating from 0.9.0 or 0.8.1:** install the plugin again – the Workbench asks at the first start, or use *Settings → DaVinci Resolve*. Your `whisper_tool.ini` and the Python packages need no change. The four prompts of the old INI template (e.g. `Transcript of a speech in English.`) count as empty; your own prompts stay. Next to your videos there can now be files `<name>.srt.<date-time>.bak`; you can delete them. JSON files that are already saved keep their old word ends. Only from 0.8.1: if `[Menu] mode = word` is your default, a media file with a lyrics file now gives one subtitle per word; choose *Sentences* for song lines.

### Transcription and subtitles

- **Prompts are empty by default.** With the prompts of the old template Whisper could leave out whole sentences
- **An existing SRT is kept.** If it differs from the new one, it stays as `<name>.srt.<date-time>.bak`. A second run in the same window does not copy its own SRT. A run without text ends with an error and leaves the SRT as it is
- If the folder of the file cannot be written, SRT and JSON go into the folder of the Workbench. If `encoding` lacks a character, the file is saved as UTF-8. The log names both cases
- **Fixed:** the last word before a silence stayed on screen until the next word. A word that is too long for its letters now ends with its last letter
- **Fixed:** replacements of several words did not work across a line or subtitle break. They now work in every place except across a real pause, also in *Word by word*. İ is matched
- **Fixed:** a number with a period at the end of a sentence was joined with the next sentence across a pause. A sentence no longer ends with a subtitle of one word if the last two can be split differently
- The gap check leaves out steady hum and noise
- With *Automatic* the default model detects the language, not the own model of the previous file
- **Full graphics memory:** the models for the word timestamps are unloaded first, then the batch is halved. If only the word timestamps do not fit, only this step is repeated
- **Fixed:** after a failed download of an alignment model, the language ran without word timestamps until the restart. The run now stops with a message, and the next start tries again. The log announces every model download
- ffmpeg errors name the cause; a video without sound says so
- pyannote sends no usage data any more (`PYANNOTE_METRICS_ENABLED=0`, unless you set it yourself)
- **Fixed:** one line without `=` in `whisper_tool.ini` reset all settings to the defaults. The line is now left out and named with its number. An INI in ANSI or UTF-16 is read; the next save writes UTF-8

### Lyrics

- A long song is computed in one pass with less graphics memory: only the first, memory-hungry part of the model runs in sections, with the same times as before. Recordings over 20 minutes run in sections of 30 seconds on the graphics card, and the log warns that some times may be wrong
- **Fixed:** the last word of a song could last until the end of the file
- **Fixed:** the same song on two audio tracks gave every line twice
- Lines of square brackets only, like `[Chorus]`, are left out

### Main window

- **Fixed:** *Start* ran a selected finished file again instead of the file added last. New files clear the selection
- **Fixed:** a countdown started only the last file or job that arrived. All of them start together
- After a change of the interface language the window restarts with the unfinished files only and without a countdown; not with an open job from DaVinci Resolve
- More formats: MTS, M2TS, MXF, M4V, MPG, MPEG, WMV, AIF, AIFF. The log names an empty folder, an SRT, a file that is already in the list and two sources with the same SRT
- The options are locked during a run. After *Cancel* the status says so
- The PC does not go to standby during any run. The shutdown countdown ends when the tick is removed or a file is added
- *Hand over to DaVinci* works only for finished jobs that are not handed over yet
- WhisperX loads in the background as soon as a speech is in the list, without using graphics memory
- Ctrl+A selects all files, Escape closes the dialogs

### DaVinci Resolve

- **Lyrics jobs start without rendering**
- **Cancel** in the plugin stops the running job in the Workbench, and the next file starts
- The Workbench keeps the folder of a job that has just been started; before, opening the Workbench could remove it
- The Workbench asks before it closes or removes a job that is not handed over yet; the plugin then shows how to go on. The plugin asks before it closes while a job waits
- Before every import the plugin checks playback, project and timeline, also for *Import SRT …*
- Warnings stand above the result; a changed selection stops the closing countdown; the window keeps its position on a monitor to the left
- SRTs for Resolve are always UTF-8. **Fixed:** with another `encoding` the hand-over failed

### Comparison

- A shift of the reference of more than 5 seconds, e.g. by the start timecode, is subtracted and named in the report. A reference whose times fit stays where it is, also for a repeated chorus
- **Fixed:** “both wrong” although B was right; Turkish I/i rules in a text with a single Turkish name
- Words that are right in another place are not in the copy field of the suggested replacements
- The audio track is named after the media file. Long report names are shortened
- Dark mode without white boxes

### Settings, texts, command line

- Better contrast of the hint texts. The dialog ends above the taskbar, a wrong number opens its tab, tooltips stay on the monitor of the mouse
- Corrected texts in all three languages
- `--nogui` takes folders, writes UTF-8 and returns 1 after an error instead of opening a dialog

### Installation and update

- **Fixed:** the result page failed on a PC without a suitable graphics card
- Before an update from GitHub the installer compares with the package list of the new version. A git clone is not overwritten: use `git pull`
- The backup of the old version stays until the update has succeeded. *Cancel* also ends pip and the model download. The old environment is deleted when the window is closed with X, too
- After *Restore the old version* the overview appears; before, the installation ran again at once
- Shortcuts start the Workbench directly, so files from a folder like `R&B` work. No command window stays open after an update from the settings
- 15 GB free space are needed only for a new environment, otherwise 2 GB

### Project

- The tests on GitHub also run the tests of the plugin and of the windows
- README shorter and in a new order, new screenshots

## [0.9.0] – 2026-12-11

Not published as a release; 0.10.0 contains it.

**Updating from 0.8.1:** install the plugin again – the Workbench asks at the first start, or use *Settings → DaVinci Resolve*. Your `whisper_tool.ini` and the Python packages need no change. If `[Menu] mode = word` is your default, a media file with a lyrics file now gives one subtitle per word; choose *Sentences* for song lines.

- **Lyrics word by word.** With mode *Word by word*, a media file with `<name>.lyric.txt` gives one subtitle per sung word, at the time it is sung. A word stays until the next word of its line starts; *Lyrics: hold line* and *Gap to the next song line* apply to the end of a line. The other modes give one subtitle per song line, as before. A sign without letters, e.g. “–”, stays with the word next to it
- **Lyrics from DaVinci Resolve.** The plugin window has two more modes: *Lyrics – song lines* and *Lyrics – word by word*. The plugin sends the audio clips of the range with their source files (`clip1=…` in `job.txt`); every clip with `<name>.lyric.txt` next to its source file gets the lyrics. The Workbench aligns each song once on its source file and places the words per clip: trimmed clips, clips split into parts and In/Out get the right times. A clip with another speed is converted, and the log names it; with a speed ramp the times do not fit. Disabled clips and audio tracks are left out. Without a lyrics file the job stops with an error that lists the checked source files. *Chars*, *Lines*, *Audio filter* and *Flickerfree* are greyed out in these modes
- `resolve/tools/probe_lyrics.lua`: test script that lists what Resolve reports for the audio clips of a timeline. Its header lists the values measured with DaVinci Resolve Studio 21.2.1.7

## [0.8.1] – 2026-11-11

**Updating from 0.8.0:** install the plugin again – the Workbench asks at the first start, or use *Settings → DaVinci Resolve*. Your `whisper_tool.ini` and the Python packages need no change.

- **Fixed:** with In and Out set in the timeline, *Transcribe* stopped with the message that Resolve did not accept the render setting `SelectAllFrames`. Resolve 21.2.0.6 answers false to `SelectAllFrames = false` on its own and true when `MarkIn` and `MarkOut` are in the same call; the plugin now sends the three together
- Before rendering, the plugin compares the range of the render job with In to Out and stops with a message if they differ. The position of the subtitles depends on that range
- An Out mark after the last frame of the timeline counts as the last frame. After the render it sits on the last frame: Resolve loses such a mark when the Deliver settings are restored and does not take it from a script. The log under *Workspace → Console* lists the In/Out marks before and after the render
- **Fixed:** after `install.bat`, *Start the Workbench* left an empty, minimized command window open. The installer now runs `Whisper_Tool.bat` without a window
- `resolve/tools/probe_render.lua`: the test script that checks which render settings Resolve takes for In to Out – run it again after a Resolve update. Its header lists the values measured with DaVinci Resolve Studio 21.2.0.6
- Tested with DaVinci Resolve Studio 21.2.0.6

## [0.8.0] – 2026-11-10

**Updating from 0.7.9:** install the plugin again – the Workbench asks at the first start, or use *Settings → DaVinci Resolve*. Your `whisper_tool.ini` needs no change: without the new key `[System] update_check` the Workbench asks GitHub for a new version at most once a day; `update_check = 0` switches that off. The Python packages need no change. To get the shortcuts and the entry under *Settings → Apps*, start `install.bat` once in the folder of the Workbench and press *Check and repair*; it changes no package that already has the tested version.

- **install.bat:** installation with a double-click. If Python is missing, it offers Python 3.13 with winget. A window then checks Python, graphics card, driver, ffmpeg, the Visual C++ Runtime, free space and the folder, and changes nothing before the blue button is pressed. It installs into `C:\WhisperX-Subtitle-Workbench` (another folder can be chosen; a folder with an existing `venv` is repaired where it is), chooses PyTorch `cu128`, `cu126` or the CPU version by the compute capability of the graphics card and installs the versions of `constraints.txt` in the order of the README. Before a change it lists which packages it updates and which it sets back to an older version, with a warning for torch, ctranslate2 and the other packages WhisperX depends on; afterwards it reports what changed. Packages that are not part of the Workbench stay. A broken `venv` is renamed to `venv-alt-…` and kept until the new one works. An interrupted installation continues at the next start. Optional, each with a tick: ffmpeg and the Visual C++ Runtime with winget, shortcuts on the desktop and in the start menu, an entry under *Settings → Apps*, the Whisper model, the plugin for DaVinci Resolve. Without an NVIDIA card it sets *Device* to `cpu`, for GTX 9xx/10xx *Precision* to `int8`, only where the default value still stands. The PC does not go to standby during the installation; everything is logged in `install.log`
- **uninstall.bat** (also *Settings → Apps → Uninstall*): removes the Python environment, the program files, the shortcuts and the entry under *Apps*, own models, the SRTs in `resolve_temp` and the plugin, each after a tick; temporary files without asking. `whisper_tool.ini` and `whisper_tool.ini.bak` always stay, as do files that do not belong to the Workbench. The report lists them with their paths and names what stays on the PC (Python, ffmpeg, Visual C++ Runtime, caches) and whether `install.bat` installed it; it is saved as `uninstall_report.txt`. Without Python, `uninstall.bat` removes only `venv` and the temporary files
- **Update from GitHub:** *Settings → General → Check for updates …* closes the Workbench and lets `install.bat` download and install the newest release; the program files of the old version stay in `update-backup\` and *Restore the old version* brings them back. `install.bat` from a new ZIP file finds the installed Workbench and updates it the same way. At the start the Workbench names a new version in the log (`[System] update_check`, at most once a day)
- **Releases** get `WhisperX-Subtitle-Workbench.zip` attached by a workflow; the README links the newest one
- **Shut down when done:** a tick next to *Start* shuts the PC down after the last file, after a countdown of 60 seconds that can be cancelled. Not after *Cancel*, not in a window the plugin started and not while a job from DaVinci Resolve is in the list. Programs with unsaved data can stop the shutdown (`shutdown /s /t 0`, without `/f`). Until then the PC does not go to standby; the log is saved as `whisper_tool_shutdown.log`
- `Whisper_Tool.bat` without a `venv` offers to start `install.bat`
- `wt_files.txt` lists the program files of a version; `python tools/manifest.py --write` writes it, a test compares it with git
- README in all three languages: installation with `install.bat` first, the manual installation after it, new sections *Uninstalling* and *Shut down when done*, new rows under *Troubleshooting*; new screenshot of the installer, new screenshots of the main window, of a DaVinci job and of *Settings → General*

## [0.7.9] – 2026-11-08

**Updating from 0.7.8:** install the plugin again – the Workbench asks at the first start, or use *Settings → DaVinci Resolve*. The plugin window starts once with its new size. Your `whisper_tool.ini` needs no change: without the new key `default_cue_chars` the Workbench takes `default_chars × default_lines`, so your subtitles stay the same. *Save as default* in the main window writes `default_cue_chars`; afterwards you can delete `default_chars`. The Python packages need no change.

- **Characters per subtitle.** *Chars* in the main window and in the plugin window is the number of characters of one subtitle, spread over its *Lines*: 84 in 2 lines gives up to 42 per line. Before, it was the number per line. The fields are called *Chars* and *Lines* (German *Zeichen* and *Zeilen*), the range is 10–400. INI: `[Layout] default_cue_chars`; without it `default_chars × default_lines`. A job or a saved choice of an older plugin, which has characters per line, is converted the same way
- **Flickerfree** is the name of the option *Smooth display* everywhere: in the plugin window, under *Settings → Subtitles → 2 · Pauses*, in the log of a DaVinci job and in the READMEs, in all three languages
- **Plugin window** smaller (600 × 320, before 600 × 392) with a gap between the blocks; *Flickerfree* stands right of *Chars* and *Lines*
- New screenshots of the main window, of a DaVinci job and of the tabs *Subtitles*, *DaVinci Resolve* and *General*

## [0.7.8] – 2026-11-08

**Updating from 0.7.7:** install the plugin again – the Workbench asks at the first start, or use *Settings → DaVinci Resolve*. The plugin window starts once with its new size. Your `whisper_tool.ini` needs no change: without the new keys the plugin window closes after 10 seconds. The Python packages need no change either; to get the newly tested versions: `venv\Scripts\python.exe -m pip install --no-deps ctranslate2==4.8.5 certifi==2026.10.23 urllib3==2.8.0 requests==2.34.2 idna==3.20 charset-normalizer==3.5.2`.

- **Plugin window closes after the import.** After an import without errors the plugin window in DaVinci Resolve closes after 10 seconds; the status line counts down. *OK* closes it at once, *Transcribe* or *Import SRT …* stops the countdown. After a warning about the number or position of the subtitles it stays open. *Settings → DaVinci Resolve → 3 · Jobs from DaVinci Resolve* has two new rows: **Close the plugin window after the hand-over, after … seconds** (`[Resolve] close_plugin`, 0 = stays open) and **Close it after a warning too** (`close_plugin_warning`). The Workbench sends both with the hand-over (`done.txt`)
- **Smooth display in the plugin window**, in a new row: *Workbench default*, *on* or *off*. It goes to the Workbench with the job and wins over `[Layout] smooth` of the INI, like language and mode; with *Workbench default* the INI counts. The plugin remembers the choice. The log of a DaVinci job shows it with the other choices of the plugin; “(INI)” marks the value from the INI
- The system check no longer lists an own model that is switched off; it lists the own models that are on
- The settings dialog takes the height that its tallest tab needs. Before, the buttons *Open INI in editor*, *Cancel* and *Save* could be cut off at the bottom. In a window made smaller by hand the tabs get shorter, not the buttons
- New screenshots of *Settings → Subtitles*, *DaVinci Resolve* and *General* in the README
- **Tested versions:** ctranslate2 4.8.5 (security fixes for loading model files, FP16 and BF16 attention on CUDA), certifi 2026.10.23, urllib3 2.8.0, requests 2.34.2, idna 3.20 and charset-normalizer 3.5.2 (downloads from Hugging Face). No other package changes

## [0.7.7] – 2026-11-07

**Updating from 0.7.6:** install the plugin again – the Workbench asks at the first start, or use *Settings → DaVinci Resolve*. Your `whisper_tool.ini` needs no change. The Python packages need no change either; to get the newly tested versions: `venv\Scripts\python.exe -m pip install --no-deps whisperx==3.8.6 pyannote-audio==4.0.7 tkinterdnd2==0.7.0`. An existing venv with Python 3.10 keeps working.

- **Tested versions:** Python 3.13.17, whisperx 3.8.6, pyannote-audio 4.0.7 and tkinterdnd2 0.7.0 in `requirements.txt`, `constraints.txt` and the three READMEs; all other packages stay the same. The installation guide uses Python 3.13 (`py -3.13`); Python 3.10 has had no security updates since October 2026
- ffmpeg 6.x to 8.x in the requirements: the Workbench only runs the ffmpeg program (decoding, audio filter, AAC for the comparison report)
- *Settings → General → Drag & drop into the window* installs tkinterdnd2 0.7.0
- The tests on GitHub run under Windows with Python 3.13 instead of 3.10

## [0.7.6] – 2026-11-07

**Updating from 0.7.5:** install the plugin again – the Workbench asks at the first start, or use *Settings → DaVinci Resolve*. Your `whisper_tool.ini` and the Python packages need no change.

- **Fixed:** the lyrics file was not found when a letter of the file names was stored in two different Unicode forms, e.g. “ç” as one character in `Kaçtım.lyric.txt` and as “c” plus cedilla in `Kaçtım.mp3`. Windows shows both alike. The Workbench now compares file names in one form (NFC) and without case, the Turkish I/ı and İ/i included. This applies to ç, ş, ğ, ö, ü, İ, â, î, û, the German umlauts and all other letters, in both directions (lyrics file → media file and back), and to the SRTs the comparison dialog suggests
- A `<name>.lyric.txt` no longer takes `<name>.<something>.mp3` as its media file (e.g. `Song.vocal.mp3`); such a file was then transcribed as speech. `Song.vocal.mp3` takes `Song.vocal.lyric.txt`

## [0.7.5] – 2026-11-07

**Updating from 0.7.4:** install the plugin again – the Workbench asks at the first start, or use *Settings → DaVinci Resolve*. Your `whisper_tool.ini` and the Python packages need no change.

- **Plugin update at the start.** If the installed plugin has another version or interface language, the Workbench asks at the start: *Yes* installs it again, *Later* asks at the next start, *No* only at the next version (`[Resolve] skip_plugin_update`). The question comes only at a start without files; with files, a job from Resolve or a plugin of another Workbench folder the log names it. A plugin that is not installed is not mentioned

## [0.7.4] – 2026-11-07

**Updating from 0.7.3:** install the plugin again under *Settings → DaVinci Resolve*. Your `whisper_tool.ini` and the Python packages need no change.

- **Own model on and off.** *Settings → Languages* has the tick **Use own model** above the rows of the own model (`use_model.<lang> = 0` = off). Without the tick the language uses the default model, and *Model*, *Precision* and the prompt tick are greyed out; they stay in the INI. Without the key the own model is on. The row of the path is now called *Model*. The system check lists a switched-off own model as “off”
- **Cancel during a step.** *Cancel* takes effect after the current batch of the transcription or of the word timestamps. Before, a long file was transcribed to the end first
- **Lyrics of long recordings.** If the whole recording does not fit into graphics memory, also after the other models are unloaded, the Workbench computes the emissions in sections of 30 seconds, with 2 seconds of overlap on each side. Files that fit keep the result of one pass
- With full graphics memory, the second attempt starts after the memory of the first one is freed. Before, the failed attempt still held its tensors during the retry
- The sound at the end of a batch takes the Windows folder from `%SystemRoot%` instead of `C:\Windows`

## [0.7.3] – 2026-11-07

**Updating from 0.7.2:** install the plugin again under *Settings → DaVinci Resolve*. Your `whisper_tool.ini` and the Python packages need no change.

- **Own model per language: precision and prompt.** *Settings → Languages* has two new rows under *Own model*: **Precision** (`compute_type.<lang>`, “as under Whisper” = `[Whisper] compute_type`) and **Use this model without a prompt** (`use_prompt.<lang> = 0`). Both count only when the language has its own model and are greyed out without one. Without a prompt the own model gets none at all, not even a custom prompt from the main window; the default model and the other languages keep theirs. For fine-tunes that were converted with another precision or recognize worse with a prompt
- **bfloat16** in the precision lists of *Whisper* and *Languages*. CTranslate2 runs it from RTX 30xx on (sm_80); on an older card the Workbench loads float16 and writes a warning into the log, on the CPU float32. The system check warns when bfloat16 is set and the card is older
- The system check names the precision and “without prompt” of an own model
- Switching between two languages loads the model again when the model or its precision differs

## [0.7.2] – 2026-11-07

**Updating from 0.7.1:** install the plugin again under *Settings → DaVinci Resolve*. The plugin window starts once with its new size. Your `whisper_tool.ini` and the Python packages need no change.

- **Chars/line and Lines/cue in the plugin window**, in a row under language and mode. They go to the Workbench with the job and win over `[Layout] default_chars` and `default_lines` of the INI, with the same limits as the main window (10–200 characters, 1–5 lines). Greyed out for *Word by word* and *Raw*. The plugin remembers them; on the first start they take the values of the INI
- The log of a DaVinci job shows characters and lines with the other choices of the plugin; “(INI)” marks values that come from the INI, e.g. for a job of an older plugin
- Placeholders with an underscore (`{chars_lo}`) are replaced in the plugin texts too

## [0.7.1] – 2026-11-07

**Updating from 0.7.0:** install the plugin again under *Settings → DaVinci Resolve*. Your `whisper_tool.ini` and the Python packages need no change.

- **Settings → DaVinci Resolve** in three sections: **1 · Plugin**, **2 · Analysis** with the check tracks (gaps, too fast, unsure words) and **3 · Jobs from DaVinci Resolve** with the behaviour at the end of a job (countdown, hand over by itself, close after the hand-over). The plugin status and the folder now stand directly next to their labels
- Texts of the interface, the log, the INI template and the three READMEs revised: shorter, one fact per sentence, no metaphors. The program is called “the Workbench” everywhere. The tooltip of “Split long sentences” pointed to a section “2 · Display time” that no longer exists; it now names “2 · Pauses”
- Comments in the code shortened, without own version numbers and without emphasis in capitals
- `CLAUDE.md` with the writing rules of the project; `tests/test_texts.py` checks them, `tools/comments.py --write` sets the comment limits in `tests/comment_limits.json`

## [0.7.0] – 2026-11-07

**Updating from 0.6.3:** close the workbench, update, then install the plugin again under *Settings → DaVinci Resolve*. In your `whisper_tool.ini` the score check is off – switch it on under *Settings → Speech detection* (recommended: 0.40). `[Resolve] extra_tracks` is taken over: as long as one of the new keys `track_gaps` and `track_fast` is missing, it takes the value of `extra_tracks`. The workbench no longer writes `extra_tracks`, and you can delete it – if it was 0, add `track_gaps = 0` and `track_fast = 0` instead. Python packages need no update.

- **Score check** (`[Score]`, *Settings → Speech detection*, under the gap check): the word timestamps of WhisperX give every word a score from 0 to 1 – how well it fits the audio at its place. Words below the threshold (recommended 0.40) were probably misrecognized or misplaced:
  - the log shows the median and the 5 % quantile of all scores, then the places below the threshold with their words and scores
  - `<name>.unsure.srt` (German `.unsicher.srt`, Turkish `.belirsiz.srt`) to jump to them in VLC or Subtitle Edit, like the list of the gap check; marked words at most 1 second apart are one entry, every entry lasts at least 0.5 seconds
  - the file gets “⚠ n unsure” in the list; the comparison dialog leaves the score files out
  - words without a score and words with fewer than 3 letters are not rated, so numbers are practically never marked. Names and foreign words land below the threshold more often
  - for speech and JSON → SRT (a JSON saved with “Keep JSON” has the scores), not for lyrics. Without scores – a language without an alignment model – the log says so in one line
  - read only: the subtitle SRT stays exactly as before
- **DaVinci Resolve:** a third subtitle track **WhisperX unsure** marks the words of the score check. *Settings → DaVinci Resolve* has one row per track instead of one tick for all: gaps (`track_gaps`), too fast subtitles (`track_fast`) and unsure words – this row is the score check itself, the same setting as under *Speech detection*. The transcript track stays the active one
- `[Score] threshold` in the INI: 0 = off, otherwise 0.05–0.95; another value gives a warning and switches the check off. Without `[Score]` the check is off, so an existing INI behaves as before; the template switches it on (0.4)

## [0.6.3] – 2026-11-06

**Updating from 0.6.2:** install the plugin again under *Settings → DaVinci Resolve*.

- `resolve_temp\` keeps the SRTs of the last **10** hand-overs instead of only the last one; the 11th deletes the oldest. Job folders are never touched

## [0.6.2] – 2026-11-05

**Updating from 0.6.1:** install the plugin again under *Settings → DaVinci Resolve*. The key `last_options` in `[Resolve]` is no longer used and can be deleted.

- **Jobs from DaVinci Resolve use the INI.** Language, mode and audio filter come from the plugin window (it remembers these three); all other settings come from the INI – prompt, characters per line and lines, and all rules from *Settings → Subtitles*. The options of the main window no longer apply to these jobs, and the workbench no longer brings back the options of the last DaVinci job. The log shows what the plugin chose and what comes from the INI. In the plugin, “as in the Workbench” is now called “Workbench default”
- **Fixed:** the plugin window did not come back at its saved size. Resolve 21.2 reports the width a little below the minimum the plugin sets (505 instead of 520), and the plugin dropped such a size as unusable
- Tested with DaVinci Resolve Studio 21.2.0.5

## [0.6.1] – 2026-11-05

**Updating from 0.6.0:** install the plugin again under *Settings → DaVinci Resolve*. The plugin window starts once with its new, smaller size.

- **Fixed: Resolve placed old subtitles.** Every hand-over used the same file name (`<Timeline>_<LANG>.srt`). Resolve does not read a file again that is already in its media pool – it placed the subtitles of the first import, e.g. word by word although the new SRT has sentences. The SRT now gets a new name every time (`<Timeline>_<LANG>_<date-time>.srt`). *Import SRT …* imports a copy with a new name, so a corrected file is read again
- The plugin compares the number of subtitles on the track with the SRT and reports a difference
- **Audio filter** as a tick in the plugin window – it goes to the workbench with the job and wins over the main window (off at first, like in the INI template)
- The plugin window starts smaller (600 × 330) and can be made smaller than before. Language, mode and audio filter are saved at once when changed, not only on *Close*

## [0.6.0] – 2026-11-05

**Updating from 0.5.x:** close the workbench, update, then install the plugin again under *Settings → DaVinci Resolve*. The new options in `[Resolve]` start with their defaults (automatic hand-over off, extra tracks on, minimize after the hand-over).

- **Plugin window:**
  - shows where the job stands in the workbench: waiting for the start, the countdown, loading, transcription and word timestamps in percent, done, error (the workbench writes `progress.txt` into the job folder)
  - **Language** and **Mode** can be chosen in the plugin; “as in the Workbench” keeps the options of the workbench window. A choice here wins over the workbench for this job
  - remembers its position, its size and the two choices (`resolve_temp\plugin.txt`)
- **Gaps and too fast subtitles as own subtitle tracks** (*Settings → DaVinci Resolve*, on by default): “WhisperX gaps” marks loud passages without text from the gap check, “WhisperX too fast” marks subtitles with more than 17 characters per second (mode *Sentences*). They are for checking in Resolve – delete the tracks afterwards. The transcript track stays the active one; nothing is added when there is nothing to show
- **Hand over by itself** (*Settings → DaVinci Resolve*, off by default): as soon as the job is transcribed, the subtitles go to the waiting plugin
- **After the hand-over** the workbench is minimized (the models stay loaded) or – with the new tick – closed. While other files are still running it is always minimized

## [0.5.1] – 2026-11-05

**Updating from 0.5.0:** close the workbench, update, then install the plugin again under *Settings → DaVinci Resolve* (the tab shows “please update”). The old folder `temp\resolve\` is removed on the next start.

- **DaVinci Resolve plugin window:**
  - it no longer starts cut off or squeezed: the layout is calculated again after the window appears, the window has a minimum size, and the hint about timeline changes and the questions are part of the status text instead of lines that are shown later (they overlapped the buttons)
  - after the import the window comes to the front with the result and stays there until *OK* (the *Close* button says *OK* then)
- **Workbench:** **→ Hand over to DaVinci** is blue and bold once the job is transcribed. After the hand-over the window minimizes itself; it stays open, so the models stay loaded for the next job
- One folder level instead of three: job folders and the SRT of the last hand-over are in `resolve_temp\` (before: `temp\resolve\` and `temp\resolve\letzte\`). Only one SRT lies there; job folders next to it are not touched

## [0.5.0] – 2026-11-05

**Updating from 0.4.x:** close the old window first. Python packages need no update, and your `whisper_tool.ini` needs no change: without the new section `[Resolve]` its defaults apply (countdown 10 seconds), the tool adds it when needed. To work with DaVinci Resolve, install the plugin under *Settings → DaVinci Resolve*.

- **DaVinci Resolve plugin** (`resolve/WhisperX_Subtitles.lua`, Resolve Studio, *Workspace → Scripts → WhisperX_Subtitles* on every page) – subtitles on a **native subtitle track**, not as Text+ titles:
  - *Transcribe* renders the main mix of the timeline as WAV – In to Out if set, otherwise the whole timeline – into `temp\resolve\<job>\` of the workbench and starts the workbench with it (`pythonw.exe`, no console window; an open workbench takes the file over and keeps its models loaded)
  - the render job is deleted afterwards; the page, the Deliver settings (saved as a temporary render preset) and the In/Out marks are restored – also after an error or *Cancel*. Left-over render jobs and presets of the plugin are removed before a new render, jobs of others are never touched
  - frames come from the API, never from timecode strings: start frame, start timecode, In/Out and end frame go into the job file (`key=value`), whatever the start of the timeline is
  - after the hand-over it switches back to the timeline of the job (by its unique ID), asks if the end of the timeline has changed, imports the SRT into the media pool bin *WhisperX* and puts it onto the first empty subtitle track, otherwise a new one: all other subtitle tracks are deactivated, the target is activated – the way Resolve 21.1.2 accepts an SRT. It checks that the clips arrived and that the first subtitle is at the expected frame, names the track `WhisperX <LANG>` (`WhisperX DE 2` if the name exists) and deletes the WAV and the job folder
  - *Import SRT …* places any SRT the same way, e.g. a translation `…_EN.srt` (the language comes from the file name, otherwise the plugin asks)
  - every step is logged under *Workspace → Console*
- **Resolve mode** in the workbench – only for files with the job file of the plugin next to them, without it nothing changes:
  - the job is listed as “*Timeline* · DaVinci Resolve” and has its own countdown, independent of the normal one; when the plugin opened the window, it is transcribed with the options of the last DaVinci job
  - **→ Hand over to DaVinci** shifts the SRT by the offset of the job and keeps it as the only file in `temp\resolve\letzte\<Timeline>_<LANG>.srt` (the previous one is deleted only after the new one is written), then tells the plugin through a result file that is written atomically
  - job folders that were cancelled, imported or left behind are removed on the next start
- New tab *Settings → DaVinci Resolve*: install / update the plugin – the folder of the workbench, the interface language and all texts of the plugin (from `lang/*.json`) are written into it –, whether it is installed and in which version, countdown for DaVinci jobs (`[Resolve] countdown`, 0 = off). The installer refuses a workbench folder with non-ASCII characters, which Resolve's Lua cannot open
- `resolve/tools/probe_subtitles.lua`: the test script that checks how Resolve places an SRT on a subtitle track – run it again after a Resolve update
- Tests for the SRT shift (25 and 29.97 fps, drop frame), the job and result files, the Resolve mode and the rule “only one last SRT”. The plugin itself is tested against a fake Resolve when the package `lupa` is installed
- Fixed: a second countdown no longer made the first one tick twice as fast
- README in all three languages: every screenshot taken again with 0.5.0, new ones of *Settings → DaVinci Resolve*, a DaVinci job ready to hand over and *Settings → Subtitles*; the plugin is named in the introduction and in the usage table

## [0.4.1] – 2026-11-04

- Fixed: in *Raw* mode a WhisperX segment with a real pause inside stayed on screen during the whole pause (e.g. 4 seconds of applause). A real pause now starts a new segment in every mode: *Sentences* and *Raw* are split there, in *Word by word* every word is its own segment anyway. A segment without word times stays as it is
- The settings dialog and the INI template say so instead of naming only *Sentences*

## [0.4.0] – 2026-11-04

**Updating from 0.3.x:** close the old window first. The settings `split_pause`, `bridge_gaps`, `min_duration` and `max_cps` are gone – they are ignored and can be deleted from your `whisper_tool.ini`. The new values `pause`, `smooth` and `pause_hold` start with their defaults (2 seconds, on, 1 second); adjust them under *Settings → Subtitles → Pauses*. Python packages need no update.

- **One pause rule instead of five settings.** Only the length of a pause counts – in the middle of a sentence or between two sentences. A *segment* is what is shown: a word in *Word by word*, a subtitle in *Sentences*.
  - A speech pause longer than `pause` seconds is a **real pause**. In *Sentences* mode a new subtitle always begins after it (this replaces *new subtitle after a speech pause*).
  - With **smooth display** (`smooth`, default on): up to `pause` seconds the segment stays until the next one starts – end and next start are exactly the same, so the subtitle track of DaVinci Resolve never flickers. After a real pause the segment stays `pause_hold` seconds more, then the screen is empty until speech starts again. Starts never move.
  - Without the tick every segment ends exactly when the speech ends.
  - The hold time must be shorter than the pause limit, otherwise a real pause would never be visible; the settings dialog and the INI check this.
  - Applies to *Sentences*, *Word by word* and *Raw*. Lyrics keep their own rules (*hold line*, *gap to the next song line*).
- *Show at least* and *Leave reading time* are gone – the pause rule keeps a segment on screen until the next one or for the hold time. Subtitles with too much text for their time (more than 17 characters per second) are still listed in the log.
- *Settings → Subtitles*: *1 · Splitting*, *2 · Pauses*, *3 · Lyrics*; the INI template follows the same order

## [0.3.2] – 2026-11-03

**Updating from 0.3.1:** nothing to do – the INI format is unchanged. If you used *Close gaps* for lyrics in DaVinci Resolve, set *Gap to the next song line* to 0 instead.

- *Settings → Subtitles* is ordered by the two questions the tool answers one after the other, so no option overlaps with another:
  - **1 · Splitting** – which words go together into one subtitle ("Sentences" only): speech pause, long sentences, short words after a comma, line balancing
  - **2 · Display time** – how long a subtitle stays on screen: show at least, reading time, keep on screen until the next subtitle; an explanation says how they work together
  - **3 · Lyrics** – own rules for song lines; *hold line* stays in the main window
- *Max. display time* was really a rule for splitting long sentences. It is now *Split long sentences: at most X seconds of speech per subtitle* under *Splitting* and no longer cuts the display time
- *Close gaps* is now *Keep on screen until the next subtitle* under *Display time* and no longer applies to lyrics – it silently overrode *Gap to the next song line*. Lyrics keep their own rules; with a gap of 0 the lines follow each other seamlessly
- *Orphan* rows are now *Move short words after a comma into the next subtitle*, with their two numbers below the tick box
- Mode names as in the main window (*Sentences*, *Word by word*, *Raw*); the INI template comments follow the same order

## [0.3.1] – 2026-11-03

- *Settings → Subtitles* is grouped: *Splitting subtitles*, *Readability (sentence mode only)*, *Flicker-free, e.g. for DaVinci Resolve (all modes)* and *Lyrics*
- Options that used to be off with "0" now have a tick box: without the tick the number field is grey and shows the recommended value, with the tick it can be edited and counts. In the INI nothing changes (0 = off as before)
- Clearer texts: every row reads as a sentence with its unit written out ("Close gaps when the pause is shorter than [2] seconds"); the recommendation for DaVinci Resolve is now one number (2 seconds) instead of "2–3"
- The settings window is a little taller, so the buttons are never cut off

## [0.3.0] – 2026-11-03

**Updating from 0.2.0:** close the old window first. The new option is off in your `whisper_tool.ini`; for DaVinci Resolve tick *Settings → Subtitles → Close gaps* (pauses shorter than 2 seconds). Python packages need no update.

- Flicker-free subtitles, e.g. for DaVinci Resolve (`[Layout] bridge_gaps`, *Settings → Subtitles → Close gaps*): if the gap to the next subtitle is shorter than the set value, the subtitle stays until the next one starts – end and next start are exactly the same, so the subtitle track never shows an empty moment. Overlaps are cut. Longer pauses stay empty, starts never move. All modes, including word by word and lyrics. Off by default (recommended for DaVinci Resolve: 2 seconds)

## [0.2.0] – 2026-11-03

**Updating from 0.1.0:** close the old window first. Your `whisper_tool.ini` stays as it is, so the new options are off. Switch them on under *Settings → Subtitles* (recommended: min. display time 1, reading speed 17, balance lines on). The abbreviation rule works right away. Python packages need no update.

- Sentence mode: minimum display time (`[Layout] min_duration`) and maximum reading speed (`[Layout] max_cps`, characters per second). Only the end of a subtitle moves into the pause after it – never into the next subtitle, never beyond `max_duration`; start and text stay unchanged. Subtitles that are still too fast are listed in the log. Word by word, raw and lyrics are not affected. Both are off (0) in an existing `whisper_tool.ini`; the template recommends 1 s and 17 characters/s
- Sentence mode: line balancing (`[Layout] balance_lines`). The words of a subtitle are spread evenly over its lines instead of filling the first line to the limit; a break after a comma is preferred, an article/preposition at the end of a line is avoided. Same words and same number of lines, so the times do not change. Off in an existing `whisper_tool.ini`, on in the template
- Sentence mode: abbreviations stay with the next word and are no sentence end (`[Abbreviations]`, editable per language under *Settings → Languages*): "Dr. Müller", "z. B. gestern", "ca. acht Uhr" are never split into two lines or two subtitles – before, "Dr." ended the subtitle. Ordinal numbers in German and Turkish stay with the next word too ("6. November"). Works with an existing `whisper_tool.ini`: a language without an entry uses the built-in list
- Fixed: the dangling word rule could make the next subtitle longer than characters/line or lines/subtitle allow. The rule now applies while the subtitles are built, so every following subtitle keeps all limits
- `constraints.txt`: exact versions of all ~110 packages of the tested installation; step 5 now installs with `-c constraints.txt`, so a new installation matches the tested one even after new package releases
- README: installation guide checked against the package data – which PyTorch build for which graphics card (GTX 10xx and older need cu126), Python 3.10.11 as the last 3.10 with a Windows installer, a warning against installing into an existing venv, `nvidia-smi` driver check, and safer backup and update steps
- Automatic tests (`tests/`, pytest) for subtitle rules, reading time, gap check, comparison, INI and language files; they run on GitHub with every push (Windows and Linux)

## [0.1.0] – 2026-11-01

First public version.

- Speech → SRT with WhisperX: sentences, word by word or raw; per-language prompt, filler words, dangling words, replacements and optional per-language model
- Lyrics alignment with MMS_FA + uroman (`<name>.lyric.txt` next to the media file)
- JSON → SRT: rebuild subtitles from a saved WhisperX result
- Gap check: loud, voice-like passages without text, with a subtitle file to jump to them
- Comparison report (HTML): A ↔ B, A ↔ reference, A ↔ B ↔ reference – verdicts, error rates, shared errors, suggested replacements, timing deviation, clickable audio; colors only for A (blue), B (purple) and reference (green)
- System check on every start; settings dialog that keeps INI comments; drag & drop; one window for all starts (only within the same version)
- Interface, log and report in English, German and Turkish (`lang/*.json`), switchable under Settings → General
- Version shown in the title bar, the first log line, the system check, Settings → General and the report footer; `--version` on the command line
