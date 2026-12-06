"""Detect the PostgreSQL 14 instance and usable host resources."""

import getpass
import os
from pathlib import Path
import shutil
import subprocess


PG_USER = os.environ.get("PG_TUNE_USER", getpass.getuser())
PG_DATA = Path(os.environ.get("PG_TUNE_DATA", str(Path.home() / "pgdata"))).expanduser().resolve()
PG_SOCKET = Path(os.environ.get("PG_TUNE_SOCKET", str(Path.home() / "pgsocket"))).expanduser().resolve()
PG_LOG = str(Path(os.environ.get("PG_TUNE_LOG", str(Path.home() / "postgres.log"))).expanduser().resolve())
PG_PORT = int(os.environ.get("PG_TUNE_PORT", "5432"))
CONNECTION = ["-h", str(PG_SOCKET), "-p", str(PG_PORT), "-U", PG_USER]


def postgres_bin():
    override = os.environ.get("PG_TUNE_BIN")
    if override:
        directory = Path(override).expanduser()
    else:
        directory = Path("/usr/lib/postgresql/14/bin")
        if not (directory / "pg_ctl").is_file():
            executable = shutil.which("pg_ctl")
            if not executable:
                raise RuntimeError("PostgreSQL 14 pg_ctl not found; set PG_TUNE_BIN")
            directory = Path(executable).resolve().parent
    for program in ("pg_ctl", "initdb", "pgbench"):
        if not (directory / program).is_file():
            raise RuntimeError(f"Missing {directory / program}")
    version = subprocess.check_output([str(directory / "pg_ctl"), "--version"], text=True)
    if not version.startswith("pg_ctl (PostgreSQL) 14."):
        raise RuntimeError(f"Expected PostgreSQL 14 tools, found {version.strip()}")
    return directory.resolve()


def usable_memory_bytes():
    """Physical RAM limited by cgroup memory, when one applies."""
    values = []
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemTotal:"):
            values.append(int(line.split()[1]) * 1024)
            break
    for path in (Path("/sys/fs/cgroup/memory.max"),
                 Path("/sys/fs/cgroup/memory/memory.limit_in_bytes")):
        try:
            value = path.read_text().strip()
            if value.isdigit() and 0 < int(value) < 1 << 60:
                values.append(int(value))
        except OSError:
            pass
    if not values:
        raise RuntimeError("Could not determine available memory")
    return min(values)


def usable_cpu_count():
    """Count CPUs available to this process, including cgroup CPU quotas."""
    count = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1
    try:
        quota, period = Path("/sys/fs/cgroup/cpu.max").read_text().split()[:2]
        if quota != "max":
            count = min(count, max(1, int(quota) // int(period)))
    except (OSError, ValueError, ZeroDivisionError):
        pass
    return max(1, count)


PG_BIN = postgres_bin()
PG_CTL = str(PG_BIN / "pg_ctl")
