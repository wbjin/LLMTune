"""The workload: one `llama bench` invocation (or one ort_bench.py call, workload onnx) -> one Measurement.

A config is a dict {knob_name: value} holding ONLY the knobs being changed.
Anything absent is left at the program's own default, so `{}` is the baseline.
System knobs (sysfs, powercfg) are not applied here; see system.py.
"""
import json
import os
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from . import platforms as P


@dataclass
class Workload:
    """What is measured. Fixed for a whole experiment, never tuned."""
    model: str = ""         # "" = the platform's default model (params/<platform>.toml)
    n_prompt: int = 512     # prompt-processing test  -> TTFT proxy
    n_gen: int = 128        # token-generation test   -> TPS
    n_depth: int = 0        # pre-filled context before each test
    reps: int = 5           # llama bench repetitions per test
    delay: int = 0          # llama bench --delay: seconds of sleep before each test
    timeout: int = 1800


@dataclass
class Measurement:
    ok: bool
    pp_tps: float = 0.0          # prompt tokens/s
    pp_tps_sd: float = 0.0
    tg_tps: float = 0.0          # generated tokens/s  (throughput)
    tg_tps_sd: float = 0.0
    ttft_s: float = 0.0          # n_prompt / pp_tps   (latency proxy, excludes sampling)
    tpot_ms: float = 0.0         # 1000 / tg_tps       (time per output token)
    wall_s: float = 0.0
    error: str = ""
    raw: list = field(default_factory=list, repr=False)


BENCH = Path(__file__).resolve().parent.parent / "ort_bench.py"


def build(cfg, knobs, wl):
    """Return (argv, env) for a config. Pure; nothing is executed."""
    plat = P.get()
    if plat.workload == "onnx":                 # ort_bench.py: model, fixed bench settings, then the knob flags
        bench = dict(plat.bench)
        argv = [plat.llama, plat.host_path(str(BENCH)), "--model", plat.host_path(wl.model or plat.model),
                "--reps", str(wl.reps), *(x for k, v in bench.items() for x in (f"--{k.replace('_', '-')}", str(v)))]
        for name, value in cfg.items():
            k = knobs[name]
            if k.layer == "flag":
                argv += [k.key, ("1" if value else "0") if k.type == "bool" else str(value)]
        return argv, dict(os.environ)
    argv = [plat.llama, "bench", "-m", plat.host_path(wl.model or plat.model), "-o", "json",
            "-p", str(wl.n_prompt), "-n", str(wl.n_gen), "-d", str(wl.n_depth),
            "-r", str(wl.reps), "--delay", str(wl.delay)]
    env = dict(os.environ)
    for name, value in cfg.items():
        k = knobs[name]
        if k.layer == "flag":
            argv += [k.key, ("1" if value else "0") if k.type == "bool" else str(value)]
        elif k.layer == "env":
            if k.type == "bool":
                env.pop(k.key, None)
                if value:
                    env[k.key] = "1"
            else:
                env[k.key] = str(value)
    if plat.windows_exe:        # WSL interop passes only the env vars listed in WSLENV
        ggml = [k for k in env if k.startswith("GGML_")]
        env["WSLENV"] = ":".join(filter(None, [os.environ.get("WSLENV", "")] + ggml))
    return argv, env


def parse(stdout, wl):
    if P.get().workload == "onnx":              # images/s stored in the throughput fields (tg_tps), latency in ms
        r = json.loads(stdout.strip().splitlines()[-1])
        return Measurement(ok=True, tg_tps=r["ips_mean"], tg_tps_sd=r["ips_sd"], tpot_ms=r["latency_ms"],
                           ttft_s=r["latency_ms"] / 1000, raw=[r])
    tests = json.loads(stdout)
    pp = next((t for t in tests if t["n_prompt"] > 0 and t["n_gen"] == 0), None)
    tg = next((t for t in tests if t["n_gen"] > 0 and t["n_prompt"] == 0), None)
    m = Measurement(ok=True, raw=tests)
    if pp:
        m.pp_tps, m.pp_tps_sd = pp["avg_ts"], pp["stddev_ts"]
        m.ttft_s = wl.n_prompt / m.pp_tps
    if tg:
        m.tg_tps, m.tg_tps_sd = tg["avg_ts"], tg["stddev_ts"]
        m.tpot_ms = 1000.0 / m.tg_tps
    return m


def run(cfg, knobs, wl):
    import time
    argv, env = build(cfg, knobs, wl)
    t0 = time.monotonic()
    p = subprocess.Popen(argv, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        stdout, stderr = p.communicate(timeout=wl.timeout)
    except subprocess.TimeoutExpired:
        # SIGTERM first, SIGKILL only if it does not exit: a hard kill of a Vulkan run is suspected in the
        # 2026-12-02 system freezes (amdgpu, native Linux)
        p.terminate()
        try:
            p.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()
            p.communicate()
        return Measurement(ok=False, error="timeout", wall_s=wl.timeout)
    p.stdout, p.stderr = stdout, stderr
    wall = time.monotonic() - t0
    if p.returncode != 0:
        return Measurement(ok=False, error=p.stderr[-2000:], wall_s=wall)
    try:
        m = parse(p.stdout, wl)
    except (json.JSONDecodeError, KeyError, ZeroDivisionError) as e:
        return Measurement(ok=False, error=f"parse: {e}\n{p.stdout[-1000:]}", wall_s=wall)
    m.wall_s = wall
    return m
