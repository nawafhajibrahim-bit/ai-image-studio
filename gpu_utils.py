import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Optional


def _read_int(path: Path, default: int = 0) -> int:
    try:
        return int(path.read_text().strip())
    except Exception:
        return default


def _find_amdgpu_paths() -> Optional[Dict[str, Optional[Path]]]:
    drm = Path("/sys/class/drm")
    if not drm.exists():
        return None
    for card in sorted(drm.glob("card[0-9]*/device")):
        driver_link = card / "driver"
        if driver_link.exists() and driver_link.resolve().name == "amdgpu":
            hwmon_dir = None
            hwmon_root = card / "hwmon"
            if hwmon_root.exists():
                mons = sorted(hwmon_root.glob("hwmon*"))
                if mons:
                    hwmon_dir = mons[0]
            return {"device": card, "hwmon": hwmon_dir}
    return None


def _query_nvidia_smi() -> Optional[dict]:
    if not shutil.which("nvidia-smi"):
        return None
    try:
        out = subprocess.check_output(
            [
                "nvidia-smi",
                "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw,clocks.sm,clocks.mem",
                "--format=csv,noheader,nounits",
            ],
            text=True,
            timeout=3,
            stderr=subprocess.DEVNULL,
        ).strip()
        if not out:
            return None
        parts = [p.strip() for p in out.splitlines()[0].split(",")]
        if len(parts) < 8:
            return None

        def _num(val: str, as_float: bool = False):
            try:
                return float(val) if as_float else int(float(val))
            except Exception:
                return 0.0 if as_float else 0

        vused = _num(parts[2])
        vtotal = _num(parts[3])
        return {
            "available": True,
            "vendor": "NVIDIA",
            "name": parts[0],
            "busy_pct": _num(parts[1]),
            "vram_used_mb": vused,
            "vram_total_mb": vtotal,
            "vram_pct": round(vused / vtotal * 100) if vtotal else 0,
            "temp_c": _num(parts[4], as_float=True),
            "power_w": _num(parts[5], as_float=True),
            "gpu_mhz": _num(parts[6]),
            "mem_mhz": _num(parts[7]),
        }
    except Exception:
        return None


def get_gpu_stats() -> dict:
    """Return live GPU metrics for NVIDIA (cross-platform) or AMD (Linux sysfs)."""
    nv = _query_nvidia_smi()
    if nv:
        return nv

    amd = _find_amdgpu_paths()
    if amd and amd["device"]:
        dev = amd["device"]
        hw = amd["hwmon"]
        busy = _read_int(dev / "gpu_busy_percent")
        vused = _read_int(dev / "mem_info_vram_used")
        vtotal = _read_int(dev / "mem_info_vram_total", default=0)
        temp_mc = _read_int(hw / "temp1_input") if hw else 0
        gpu_hz = _read_int(hw / "freq1_input") if hw else 0
        mem_hz = _read_int(hw / "freq2_input") if hw else 0
        pwr_uw = _read_int(hw / "power1_average") if hw else 0
        if pwr_uw == 0 and hw:
            pwr_uw = _read_int(hw / "power1_input")
        return {
            "available": True,
            "vendor": "AMD",
            "name": "AMD Radeon GPU (amdgpu)",
            "busy_pct": busy,
            "vram_used_mb": round(vused / 1024 / 1024),
            "vram_total_mb": round(vtotal / 1024 / 1024),
            "vram_pct": round(vused / vtotal * 100) if vtotal else 0,
            "temp_c": round(temp_mc / 1000, 1),
            "gpu_mhz": round(gpu_hz / 1_000_000),
            "mem_mhz": round(mem_hz / 1_000_000),
            "power_w": round(pwr_uw / 1_000_000, 1),
        }

    return {
        "available": False,
        "vendor": "Unknown",
        "name": platform.processor() or "CPU",
        "busy_pct": 0,
        "vram_used_mb": 0,
        "vram_total_mb": 0,
        "vram_pct": 0,
        "temp_c": 0,
        "gpu_mhz": 0,
        "mem_mhz": 0,
        "power_w": 0,
    }


def detect_sd_devices(sd_cli_path: Path) -> List[dict]:
    """Run `sd-cli --list-devices` to discover ggml compute backends."""
    if not sd_cli_path.is_file():
        return []
    try:
        out = subprocess.check_output(
            [str(sd_cli_path), "--list-devices"],
            text=True,
            timeout=5,
            stderr=subprocess.STDOUT,
        )
        devices = []
        for line in out.splitlines():
            if "\t" in line:
                name, desc = line.split("\t", 1)
                devices.append({"id": name.strip(), "description": desc.strip()})
        return devices
    except Exception:
        return []


def detect_hardware_profile(sd_cli_path: Path) -> dict:
    """Detect OS, GPU, VRAM, compute backend, and recommended sd-cli flags."""
    stats = get_gpu_stats()
    devices = detect_sd_devices(sd_cli_path)

    primary_device = "CPU"
    backend_type = "CPU"
    for d in devices:
        did = d["id"].lower()
        if did.startswith("cuda"):
            primary_device = d["description"]
            backend_type = "CUDA"
            break
        if did.startswith("vulkan"):
            primary_device = d["description"]
            backend_type = "Vulkan"
            break
        if did.startswith("rocm") or did.startswith("hip"):
            primary_device = d["description"]
            backend_type = "ROCm"
            break

    if primary_device == "CPU" and stats.get("available"):
        primary_device = stats.get("name", "GPU")

    vram_mb = stats.get("vram_total_mb", 0)
    low_vram = 0 < vram_mb <= 4500

    return {
        "os": platform.system(),
        "arch": platform.machine(),
        "sd_cli_installed": sd_cli_path.is_file(),
        "backend": backend_type,
        "gpu_name": primary_device,
        "vram_total_mb": vram_mb,
        "devices": devices,
        "recommended": {
            "vae_tiling": True,
            "offload_to_cpu": low_vram,
            "max_recommended_size": 512 if low_vram else 768,
        },
    }
