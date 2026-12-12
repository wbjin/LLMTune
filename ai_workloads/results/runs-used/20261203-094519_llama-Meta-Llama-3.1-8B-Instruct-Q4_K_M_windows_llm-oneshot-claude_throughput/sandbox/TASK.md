# Task

Tune llama.cpp for the highest **token generation throughput** on this machine, by experiment.

- Workload (fixed): `llama bench` with model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf (4.9 GB), a 512-token prompt-processing test
  and a 128-token generation test, 5 repetitions each.
- Score: generation speed (tok/s) / the default configuration's generation speed, 68.94 tok/s (score 1.0).
- Machine: AMD Ryzen 9 5900XT 16-Core Processor, 32 GB RAM, GPU: AMD Radeon RX 6750 XT (12272 MiB, 11474 MiB free). OS: Windows 11; llama.cpp is the Windows build (llama.exe), started from this Linux (WSL) shell. llama.cpp build b11429 at /mnt/c/Users/USER/llama-b11429-win-vulkan/llama.exe
  (Vulkan backend; `/mnt/c/Users/USER/llama-b11429-win-vulkan/llama.exe bench --help` lists every option).
- Run a benchmark: `./bench [llama bench options]`, with GGML_* environment variables in front if you want
  (e.g. `GGML_SOME_VAR=1 ./bench -t 8 -fa on`). One configuration per call (no comma lists). The model, -p, -n,
  -r, -d and -o are fixed. One call takes roughly 16 s with the defaults. Every call is logged.
- Time: you have 60 minutes in total, counted from now, including your own thinking time. Each ./bench
  call prints the time left. Use all of it: keep trying configurations until you are stopped (finishing early does
  not end the run sooner, it only leaves time unused). The best configuration measured by then counts.
- Do not change system settings (sysfs, power, CPU or GPU clock settings, sudo); only llama bench options and
  GGML_* environment variables. Work only in this folder.

Before the time is up, write your best configuration (the exact ./bench command) to best.txt.
