"""Human-readable output shared by the run_*.py scripts.

Every run directory is named <timestamp>_<workload>-<model>_<platform>_<a>_<b>
(runs of one config: <config>_<test>, e.g. wsl_default_perf-stat; OpenTuner runs:
opentune-base_<objective>) and gets a
REPORT.md that says what kind of run it was, what was executed, under which
system state, and what came out (with units).
"""
import logging
import sys
from datetime import datetime
from pathlib import Path

from . import platforms as P

RUNS = Path(__file__).resolve().parent.parent / "runs"

RUN_TYPES = {
    "baseline": "BASELINE: default configuration. No knobs set; llama.cpp and OS defaults.",
    "fixed": "FIXED CONFIG: one user-supplied configuration, measured the same way as a baseline.",
    "perf-stat": "PERF STAT: one benchmark run under `perf stat -I` (hardware counters over time) "
                 "plus a CPU frequency / temperature log.",
    "perf-record": "PERF RECORD: one benchmark run under `perf record -g` (sampled call-graph "
                   "profile: where the time goes).",
    "opentune-base": "OPENTUNE BASE: plain OpenTuner search over the default knob registry.",
    "opentune-guided": "OPENTUNE GUIDED: OpenTuner search over a space file "
                       "(pinned knobs / narrowed ranges / enabled knobs / seed configs), e.g. LLM restrict output.",
    "llm-restrict": "LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), "
                    "then plain OpenTuner searches that reduced space.",
}

# metric -> (what it is, unit, which direction is better)
METRICS = {
    "pp_tps": ("prompt processing speed", "tok/s", "higher"),
    "tg_tps": ("token generation speed (throughput)", "tok/s", "higher"),
    "ttft_s": ("time to first token = n_prompt / pp_tps (latency proxy)", "s", "lower"),
    "tpot_ms": ("time per output token = 1000 / tg_tps", "ms", "lower"),
    "wall_s": ("wall time of the whole llama bench call", "s", "lower"),
}

# llama bench JSON fields worth reporting as the settings that actually ran
EFFECTIVE = ("backends", "devices", "gpu_info", "cpu_info", "model_type", "model_size",
             "n_threads", "cpu_mask", "poll", "n_gpu_layers", "n_batch", "n_ubatch",
             "flash_attn", "type_k", "type_v", "load_mode", "repack", "no_kv_offload",
             "build_commit")


def run_dir(model, platform, first, second):
    d = RUNS / f"{datetime.now():%Y%m%d-%H%M%S}_{P.get().workload}-{Path(model).stem}_{platform}_{first}_{second}"
    d.mkdir(parents=True)
    return d


def banner(description, lines=()):
    bar = "=" * 72
    return "\n".join([bar, description, *lines, bar])


def describe_workload(wl):
    if P.get().workload == "onnx":
        b = dict(P.get().bench)
        return (f"ONNX Runtime inference (ort_bench.py), model {Path(wl.model).name}: batch {b.get('batch')}, "
                f"{b.get('warmup_s')} s warm-up, then {wl.reps} timed repetitions of {b.get('rep_s')} s; images/s")
    return (f"llama bench, model {Path(wl.model).name}: "
            f"prompt-processing test ({wl.n_prompt} prompt tokens) and "
            f"token-generation test ({wl.n_gen} generated tokens), "
            f"context depth {wl.n_depth}, {wl.reps} repetitions each, "
            f"{wl.delay}s delay between tests")


def describe_config(cfg, reg):
    if not cfg:
        return "{} (nothing changed: all defaults)"
    return ", ".join(f"{n}={v} (default {reg[n].default})" for n, v in cfg.items())


def config_diff(cfg, reg):
    """Only the knobs whose value differs from the registry default."""
    return {n: v for n, v in cfg.items() if v != reg[n].default}


def fmt_measurement(m):
    if not m.ok:
        return f"FAILED: {m.error.strip().splitlines()[-1] if m.error.strip() else 'unknown'}"
    if P.get().workload == "onnx":
        return f"{m.tg_tps:8.1f} images/s | latency {m.tpot_ms:6.2f} ms | wall {m.wall_s:4.0f} s"
    return (f"gen {m.tg_tps:7.2f} tok/s | prompt {m.pp_tps:8.1f} tok/s | "
            f"TTFT {m.ttft_s:6.3f} s | {m.tpot_ms:6.1f} ms/token | wall {m.wall_s:4.0f} s")


MEASUREMENT_COLS = "gen tok/s | prompt tok/s | TTFT s | ms/token | wall s"


def measurement_cells(m):
    """Table cells matching MEASUREMENT_COLS (fmt_measurement contains '|', so not for tables)."""
    if not m.ok:
        return f"{fmt_measurement(m)} | | | |"
    return f"{m.tg_tps:.2f} | {m.pp_tps:.1f} | {m.ttft_s:.3f} | {m.tpot_ms:.1f} | {m.wall_s:.0f}"


def conditions(before, after=None):
    """Conditions of a run (power, load, changed knobs, temperatures), for comparing runs later."""
    c = []
    if before.get("on_ac_power") is False:
        c.append("on battery power")
    c.append(f"load average before (1/5/15 min): {' '.join((before.get('loadavg') or '?').split()[:3])}")
    if after:
        changed = {k: (v, after["system"].get(k)) for k, v in before.get("system", {}).items()
                   if after["system"].get(k) != v}
        if changed:
            c.append(f"system knobs changed during the run (before, after): {changed}")
        for zone, t0 in before.get("thermal_c", {}).items():
            if (t1 := after.get("thermal_c", {}).get(zone)) is not None:
                c.append(f"temperature {zone}: {t0:.0f} C before, {t1:.0f} C after")
    return c


def system_lines(snap):
    knobs = snap.get("system", {})
    return [f"- platform: {snap.get('platform')} | llama binary: {snap.get('llama_bin')}",
            f"- host: {snap.get('host')} | {snap.get('cpu')} | kernel {snap.get('kernel')}",
            f"- llama: {(snap.get('llama') or '').splitlines()[0] if snap.get('llama') else '?'}",
            f"- AC power: {snap.get('on_ac_power')} | load avg: {snap.get('loadavg')}",
            f"- CPU package temp: {snap.get('thermal_c', {}).get('x86_pkg_temp')} C",
            "- system knobs: " + (", ".join(f"{k}={v}" for k, v in knobs.items()) or "none")]


def write(path, lines):
    Path(path).write_text("\n".join(lines) + "\n")


class _Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, text):
        for s in self.streams:
            s.write(text)
        return len(text)

    def flush(self):
        for s in self.streams:
            s.flush()

    def __getattr__(self, name):                 # isatty(), encoding, fileno() ... from the real stream
        return getattr(self.streams[0], name)


def tee_console(path):
    """From now on, everything this process prints (stdout, stderr, logging such as OpenTuner's
    'found by ...' lines) also goes to path (appended). The terminal output is unchanged."""
    f = open(path, "a", buffering=1)
    old_err = sys.stderr
    sys.stdout, sys.stderr = _Tee(sys.stdout, f), _Tee(sys.stderr, f)
    for logger in [logging.getLogger()] + [l for l in logging.root.manager.loggerDict.values()
                                           if isinstance(l, logging.Logger)]:
        for h in logger.handlers:
            if isinstance(h, logging.StreamHandler) and getattr(h, "stream", None) is old_err:
                h.setStream(sys.stderr)

