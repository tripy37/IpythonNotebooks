"""
Modern ADB helper for IPython/Jupyter notebooks.
Uses the system `adb` binary (Android platform-tools) instead of bundled tools.
Requires: adb on PATH, USB debugging enabled on the device.
"""

import subprocess
import shlex
from pathlib import Path
from typing import Optional, List, Dict, Any


class ADBError(Exception):
    """Raised when an ADB command fails."""
    pass


def run_adb(
    args: List[str],
    serial: Optional[str] = None,
    timeout: int = 30,
    check: bool = True,
) -> subprocess.CompletedProcess:
    """Run an adb command. Returns CompletedProcess."""
    cmd = ["adb"]
    if serial:
        cmd.extend(["-s", serial])
    cmd.extend(args)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as e:
        raise ADBError(f"ADB command timed out after {timeout}s: {' '.join(cmd)}") from e
    except FileNotFoundError:
        raise ADBError("adb not found on PATH. Install Android platform-tools.")

    if check and result.returncode != 0:
        raise ADBError(
            f"ADB command failed (exit {result.returncode}): {' '.join(cmd)}\n"
            f"stderr: {result.stderr.strip()}"
        )
    return result


def list_devices() -> List[Dict[str, str]]:
    """Return list of connected devices as [{'serial': ..., 'state': ...}, ...]."""
    result = run_adb(["devices", "-l"], check=True)
    devices = []
    for line in result.stdout.strip().splitlines()[1:]:  # skip header
        if not line.strip():
            continue
        parts = line.split()
        if len(parts) >= 2:
            devices.append({"serial": parts[0], "state": parts[1]})
    return devices


def get_prop(prop: str, serial: Optional[str] = None) -> str:
    """Get a single Android property via getprop."""
    result = run_adb(["shell", "getprop", prop], serial=serial)
    return result.stdout.strip()


def shell(cmd: str, serial: Optional[str] = None, timeout: int = 60) -> str:
    """Run a shell command on the device and return stdout."""
    result = run_adb(["shell", cmd], serial=serial, timeout=timeout)
    return result.stdout


def pull(remote: str, local: str, serial: Optional[str] = None) -> None:
    """Pull a file or directory from the device."""
    Path(local).parent.mkdir(parents=True, exist_ok=True)
    run_adb(["pull", remote, local], serial=serial, timeout=300)


def push(local: str, remote: str, serial: Optional[str] = None) -> None:
    """Push a file or directory to the device."""
    run_adb(["push", local, remote], serial=serial, timeout=300)


def logcat(
    serial: Optional[str] = None,
    filters: Optional[str] = None,
    lines: int = 100,
    clear: bool = False,
) -> str:
    """Fetch recent logcat output. Optionally clear the buffer first."""
    if clear:
        run_adb(["logcat", "-c"], serial=serial, check=False)
    args = ["logcat", "-d", "-t", str(lines)]
    if filters:
        args.extend(filters.split())
    result = run_adb(args, serial=serial, timeout=30)
    return result.stdout


def dumpsys(service: str, serial: Optional[str] = None) -> str:
    """Run dumpsys for a given service (e.g. 'battery', 'activity', 'package')."""
    return shell(f"dumpsys {service}", serial=serial, timeout=60)


def device_info(serial: Optional[str] = None) -> Dict[str, Any]:
    """Collect a basic device info dictionary."""
    info = {
        "serial": serial or "default",
        "model": get_prop("ro.product.model", serial),
        "brand": get_prop("ro.product.brand", serial),
        "device": get_prop("ro.product.device", serial),
        "android_version": get_prop("ro.build.version.release", serial),
        "sdk": get_prop("ro.build.version.sdk", serial),
        "fingerprint": get_prop("ro.build.fingerprint", serial),
        "bootloader": get_prop("ro.bootloader", serial),
        "abi": get_prop("ro.product.cpu.abi", serial),
    }
    # Battery if available
    try:
        battery_raw = dumpsys("battery", serial)
        info["battery_raw_snippet"] = "\n".join(battery_raw.splitlines()[:20])
    except ADBError:
        info["battery_raw_snippet"] = None
    return info
