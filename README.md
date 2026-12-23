# Modern ADB + IPython Notebooks Framework

This repository contains IPython/Jupyter notebooks for Android device backup and diagnostics using ADB.

## Status

- **Legacy** (`Android_Devices/`): Original ~2015-era notebooks targeting a specific Allwinner (sunxi) tablet. Python 2, bundled binaries, raw NAND dumps. Kept for reference.
- **Modern** (`modern/`): Python 3 helpers and notebooks that use the system `adb` (Android platform-tools). General-purpose diagnostics and selective backups.

## Prerequisites

1. Install [Android platform-tools](https://developer.android.com/tools/releases/platform-tools) and ensure `adb` is on your PATH.
2. Enable USB debugging on the Android device.
3. Python 3.8+ with Jupyter:
   ```bash
   pip install -r modern/requirements.txt
   ```

## Quick start

```bash
# List devices
adb devices

# Launch Jupyter
jupyter notebook modern/notebooks/
```

Or open the notebooks in VS Code.

## Structure

```
modern/
  src/adb_utils.py          # Reusable Python 3 ADB helpers
  notebooks/
    01_device_info.ipynb    # Basic device info + diagnostics starter
  requirements.txt
Android_Devices/            # Legacy Allwinner material (archived)
```

## Modernization notes

- No bundled `adb` or sunxi tools — use official platform-tools.
- Prefer pure-Python wrappers or `subprocess` over shell magic where practical.
- Device serial is explicit so multiple devices are supported.
- Partition dumping via raw `dd` is rarely appropriate on modern devices (dynamic partitions, A/B, encryption). Use `adb pull`, `dumpsys`, `logcat`, and bugreports instead.

## Contributing / next steps

- Expand diagnostics (battery, processes, packages, crash logs).
- Add selective backup flows.
- Optional pure-Python ADB backend (e.g. `adb-shell`) for environments without the `adb` binary.
