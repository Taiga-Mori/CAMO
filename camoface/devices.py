"""Compute devices for tracking and face swap, with their current load."""
from __future__ import annotations

import subprocess


def _cuda_devices() -> list[dict]:
    try:
        import torch

        if not torch.cuda.is_available():
            return []
        count = torch.cuda.device_count()
    except Exception:
        return []
    devices = {}
    for index in range(count):
        try:
            name = torch.cuda.get_device_name(index)
        except Exception:
            name = "GPU"
        devices[str(index)] = {"value": str(index), "name": f"CUDA:{index} {name}", "kind": "cuda"}
    # nvidia-smi は全 GPU に番号を振るが、torch は見える GPU だけに振る。UUID で対応づける。
    try:
        uuids = {str(torch.cuda.get_device_properties(index).uuid): str(index) for index in range(count)}
        result = subprocess.run(["nvidia-smi", "--query-gpu=uuid,index,utilization.gpu,memory.used,memory.total",
                                 "--format=csv,noheader,nounits"], check=True, capture_output=True, text=True, timeout=3)
        for line in result.stdout.splitlines():
            parts = [part.strip() for part in line.split(",")]
            index = uuids.get(parts[0].removeprefix("GPU-")) if len(parts) == 5 else None
            if index is not None:
                device = devices[index]
                device.update(usage=float(parts[2]), memory_used=float(parts[3]), memory_total=float(parts[4]))
                if parts[1] != index:  # CUDA_VISIBLE_DEVICES で番号がずれているときは実際の番号も示す
                    device["name"] += f" (GPU {parts[1]})"
    except (FileNotFoundError, subprocess.SubprocessError, ValueError, AttributeError):
        pass
    # nvidia-smi が使えない・UUID が合わないときは、torch 経由の NVML で使用率とメモリを取る
    for index, device in devices.items():
        if "usage" in device:
            continue
        try:
            device["usage"] = float(torch.cuda.utilization(int(index)))
            device["memory_total"] = float(torch.cuda.get_device_properties(int(index)).total_memory // 2**20)
            device["memory_used"] = float(torch.cuda.device_memory_used(int(index)) // 2**20)
        except Exception:
            pass
    return list(devices.values())


def _mps_device() -> dict | None:
    try:
        import torch

        if torch.backends.mps.is_available():
            return {"value": "mps", "name": "Apple GPU (MPS / Core ML)", "kind": "mps"}
    except Exception:
        pass
    return None


def _cpu_device() -> dict:
    device = {"value": "cpu", "name": "CPU", "kind": "cpu"}
    try:
        import psutil

        device.update(usage=psutil.cpu_percent(interval=0.1), memory_percent=psutil.virtual_memory().percent)
    except Exception:
        pass
    return device


def detect_compute_devices() -> list[dict]:
    """GPUs first (fastest first in the list is chosen by default), the CPU last."""
    devices = _cuda_devices()
    mps = _mps_device()
    if mps is not None:
        devices.append(mps)
    devices.append(_cpu_device())
    return devices
