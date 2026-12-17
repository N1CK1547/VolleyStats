# VolleyStats

English | [Türkçe](README.tr.md) | [Русский](README.md)

Free volleyball scouting and match statistics software for school teams and clubs with limited budgets. Track scores and lineups, record player actions, review statistics and watch match video while scouting.

## Windows installation

Download `VolleyStats-Setup-1.0.0.exe` from [Releases](https://github.com/N1CK1547/VolleyStats/releases/latest). Video requires FFmpeg: the installer offers to install it through winget. You can also install FFmpeg separately and add it to PATH, or place `ffmpeg.exe` next to the application.

To build the installer, install Inno Setup 6 and the dependencies in `requirements.txt`, then run `powershell -ExecutionPolicy Bypass -File installer/build.ps1`.

## Run from source

You need Python 3 and Tk for the interface. Windows is required to build the executable. In PowerShell, from the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe volley_scout_improved.py
```

To build the Windows application:

```powershell
.\.venv\Scripts\python.exe build_capture.py
```

The executable appears in the project folder. The build includes dependencies and FFmpeg; review their redistribution terms before distributing a binary.

## Video

Open a match and select “Source…”. Enter a direct IP camera stream URL, use a local OBS source or select a video file for a trial run. Cameras require an RTSP or HTTP(S) stream URL, rather than the camera's administration page. For OBS, configure the receiver in the app first, then start sending from OBS as instructed in the window.

You can record video to disk and watch it while scouting. Enabling local network streaming generates a viewing link. Network access is off by default. Share the link only with trusted people: anyone with the link and network access can watch until the session ends.

## Formats

The app imports and exports Data Volley matches in `.dvw` format and reads VolleyStation `.vsm` files. Compatibility with specific format extensions may depend on the software version that created the file. Back up working match files before sharing them.

## Privacy

Match data and recordings are saved locally in the files selected by the user. The source contains no built-in analytics service or mechanism for sending statistics to the developer. Camera connections, OBS and optional streaming use the network. Devices on the network can see connections; local processes may see the camera URL in FFmpeg's command-line arguments.

Do not publish recordings, match files, logs or streaming links without participants' consent. The `capture.log` file is created alongside the recording. Source URLs are filtered, but inspect the log before sharing it.

Before publishing, review Git history and commit author metadata. You can use a pseudonym and the GitHub `noreply` email from your account settings. GitHub receives connection data; public repositories and commit metadata are visible to others.

## Checks

Integration checks generate synthetic video with FFmpeg. Interface checks require a graphical desktop:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

## Licenses

Project source code is distributed under the MIT License. The player uses hls.js under Apache License 2.0; its license is in `video_assets/HLS-LICENSE.txt`. Python dependencies and FFmpeg have their own licensing terms.
