# Task

Tune ONNX Runtime for the highest **inference throughput** (images/s) on this machine, by experiment.

- Workload (fixed): resnet50-v1-12.onnx (ResNet-50 image classification, 0.10 GB) at batch size 1, run by
  ort_bench.py (in this folder, read-only): 2 s warm-up, then 5 timed repetitions of 2 s each,
  random input data.
- Score: throughput (images/s) / the default configuration's throughput, 334.5 images/s (score 1.0).
- Machine: AMD Ryzen 9 5900XT 16-Core Processor, 32 GB RAM, GPU: AMD Radeon RX 6750 XT. OS: Windows 11; ort_bench.py runs in Windows Python (python.exe), started from this Linux (WSL) shell. ONNX Runtime with the DirectML execution provider
  (onnxruntime-directml), in Windows Python.
- Run a benchmark: `./bench [ort_bench.py options]` (e.g. `./bench --graph-opt extended --io-binding 1`).
  `./bench --help` lists the options; ort_bench.py shows what each one does. One configuration per call.
  --model, --batch, --reps, --rep-s and --warmup-s are fixed. One call takes roughly 14 s with the defaults.
  Every call is logged.
- Time: you have 30 minutes in total, counted from now, including your own thinking time. Each ./bench
  call prints the time left. Use all of it: keep trying configurations until you are stopped (finishing early does
  not end the run sooner, it only leaves time unused). The best configuration measured by then counts.
- Do not change system settings (power, CPU or GPU clock settings, admin rights); only ort_bench.py options.
  Work only in this folder.

Before the time is up, write your best configuration (the exact ./bench command) to best.txt.
