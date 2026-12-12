"""ONNX Runtime inference benchmark (non-LLM workload, e.g. ResNet-50 image classification).

Runs on the machine that has the GPU (here: Windows Python with onnxruntime-directml, started from WSL by
test_helper_functions/workload.py, like llama.exe). Self-contained: no imports from this repo.

One call = one evaluation: create a session with the given options, warm up for --warmup-s, then --reps timed
repetitions of --rep-s seconds each; throughput per repetition = images / s. Input = random data of the model's
input shape with the batch dimension set to --batch (speed does not depend on the pixel values).
Prints one JSON object on stdout; exits non-zero on any error (incl. a requested execution provider that
did not load: no silent CPU fallback).

    python ort_bench.py --model resnet50-v1-12.onnx --batch 1 --reps 5 --rep-s 2 [--ep dml ...]
    python ort_bench.py --info
"""
import argparse
import ctypes
import json
import sys
import time

import numpy as np
import onnxruntime as ort

PROVIDER = {"dml": "DmlExecutionProvider", "cpu": "CPUExecutionProvider"}
GRAPH_OPT = {"disable": ort.GraphOptimizationLevel.ORT_DISABLE_ALL, "basic": ort.GraphOptimizationLevel.ORT_ENABLE_BASIC,
             "extended": ort.GraphOptimizationLevel.ORT_ENABLE_EXTENDED, "all": ort.GraphOptimizationLevel.ORT_ENABLE_ALL}
PRIO = {"normal": 0x20, "above_normal": 0x8000, "high": 0x80}       # Windows priority classes (high: no admin needed)


def b(s):
    return s in ("1", "true", "True")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--info", action="store_true")
    p.add_argument("--model")
    p.add_argument("--batch", type=int, default=1)
    p.add_argument("--reps", type=int, default=5)
    p.add_argument("--rep-s", type=float, default=2.0)
    p.add_argument("--warmup-s", type=float, default=2.0)
    # tunables (defaults = ONNX Runtime's own defaults, DirectML provider)
    p.add_argument("--ep", choices=PROVIDER, default="dml")
    p.add_argument("--intra-op-threads", type=int, default=0)
    p.add_argument("--inter-op-threads", type=int, default=0)
    p.add_argument("--execution-mode", choices=["sequential", "parallel"], default="sequential")
    p.add_argument("--graph-opt", choices=GRAPH_OPT, default="all")
    p.add_argument("--mem-pattern", default="1")
    p.add_argument("--cpu-mem-arena", default="1")
    p.add_argument("--allow-spinning", default="1")
    p.add_argument("--dynamic-block-base", type=int, default=0)
    p.add_argument("--disable-prepacking", default="0")
    p.add_argument("--fix-batch-dim", default="0")
    p.add_argument("--io-binding", default="0")
    p.add_argument("--dml-perf-pref", choices=["default", "high_performance", "minimum_power"], default="default")
    p.add_argument("--dml-disable-metacommands", default="0")
    p.add_argument("--dml-disable-graph-fusion", default="0")
    p.add_argument("--prio", choices=PRIO, default="normal")
    a = p.parse_args()

    if a.info:
        print(json.dumps({"onnxruntime": ort.__version__, "providers": ort.get_available_providers(),
                          "python": sys.version.split()[0], "numpy": np.__version__}))
        return
    if a.prio != "normal":
        k32 = ctypes.windll.kernel32
        k32.SetPriorityClass(k32.GetCurrentProcess(), PRIO[a.prio])

    so = ort.SessionOptions()
    so.intra_op_num_threads = a.intra_op_threads
    so.inter_op_num_threads = a.inter_op_threads
    so.execution_mode = ort.ExecutionMode.ORT_PARALLEL if a.execution_mode == "parallel" else ort.ExecutionMode.ORT_SEQUENTIAL
    so.graph_optimization_level = GRAPH_OPT[a.graph_opt]
    so.enable_mem_pattern = b(a.mem_pattern)
    so.enable_cpu_mem_arena = b(a.cpu_mem_arena)
    so.add_session_config_entry("session.intra_op.allow_spinning", "1" if b(a.allow_spinning) else "0")
    so.add_session_config_entry("session.dynamic_block_base", str(a.dynamic_block_base))
    so.add_session_config_entry("session.disable_prepacking", "1" if b(a.disable_prepacking) else "0")
    if b(a.dml_disable_graph_fusion):
        so.add_session_config_entry("ep.dml.disable_graph_fusion", "1")
    providers = [PROVIDER[a.ep]]
    opts = [{}]
    if a.ep == "dml":
        opts = [{"performance_preference": a.dml_perf_pref,
                 "disable_metacommands": "true" if b(a.dml_disable_metacommands) else "false"}]

    t0 = time.perf_counter()
    inp0 = None
    if b(a.fix_batch_dim):                 # static batch size: lets the provider plan for one shape
        tmp = ort.InferenceSession(a.model, providers=["CPUExecutionProvider"])
        inp0 = tmp.get_inputs()[0]
        dim = inp0.shape[0]
        if isinstance(dim, str):
            so.add_free_dimension_override_by_name(dim, a.batch)
        del tmp
    sess = ort.InferenceSession(a.model, sess_options=so, providers=providers, provider_options=opts)
    session_s = time.perf_counter() - t0
    used = sess.get_providers()
    if used[0] != PROVIDER[a.ep]:
        raise SystemExit(f"requested {PROVIDER[a.ep]} but the session uses {used}")
    inp = sess.get_inputs()[0]
    shape = [a.batch] + [d if isinstance(d, int) else 1 for d in inp.shape[1:]]
    x = np.random.default_rng(0).standard_normal(shape, dtype=np.float32)
    out_name = sess.get_outputs()[0].name

    if b(a.io_binding):                    # input copied to the device once; output stays on the device
        dev = "dml" if a.ep == "dml" else "cpu"
        binding = sess.io_binding()
        binding.bind_ortvalue_input(inp.name, ort.OrtValue.ortvalue_from_numpy(x, dev, 0))
        binding.bind_output(out_name, dev)
        step = lambda: sess.run_with_iobinding(binding)
        finish = lambda: binding.copy_outputs_to_cpu()      # waits for the device: the timed work is complete
    else:
        feed = {inp.name: x}
        step = lambda: sess.run([out_name], feed)
        finish = lambda: None                                # run() returns outputs on the CPU: already complete

    end = time.perf_counter() + a.warmup_s
    while time.perf_counter() < end:
        step()
    finish()                               # queued warm-up work must not spill into the first repetition
    reps = []
    for _ in range(a.reps):
        n, t = 0, time.perf_counter()
        end = t + a.rep_s
        while time.perf_counter() < end:
            step()
            n += 1
        finish()
        reps.append(n * a.batch / (time.perf_counter() - t))
    print(json.dumps({"onnxruntime": ort.__version__, "providers_used": used, "input": inp.name, "shape": shape,
                      "session_s": round(session_s, 3), "ips": reps, "ips_mean": float(np.mean(reps)),
                      "ips_sd": float(np.std(reps, ddof=1)) if len(reps) > 1 else 0.0,
                      "latency_ms": 1000.0 * a.batch / float(np.mean(reps))}))


if __name__ == "__main__":
    main()
