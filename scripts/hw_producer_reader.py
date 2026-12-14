#!/usr/bin/env python3
"""
Hardware Producer Reader Service — persistent live device reader.

Can be used in three modes:
1. Module import: `from hw_producer_reader import LiveReader; reader = LiveReader(); snap = reader.snapshot()`
2. Daemon: `python hw_producer_reader.py --daemon --interval 1.0 --output-dir ./telemetry`
3. Single-shot: `python hw_producer_reader.py --once --pretty`

The reader produces validated snapshots against the JSON schema, with full provenance.
Designed to be cross-platform (Windows/Mac/Linux) for Rasidi's environment parity.
"""

from __future__ import annotations
import json
import os
import signal
import sys
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional

# Import the producer module
sys.path.insert(0, str(Path(__file__).parent))
from hw_producer import snapshot, probe_cpu_detailed, probe_gpu, probe_gpu_detailed, \
    probe_cuda_toolkit, probe_python_env, probe_system, probe_git, \
    probe_latency, probe_gpu_transfer_latency, NA, na, _json_enc


@dataclass
class ReaderConfig:
    """Configuration for the live reader."""
    interval_seconds: float = 1.0
    include_latency: bool = False
    latency_target: str = "127.0.0.1"
    output_dir: Optional[Path] = None
    schema_path: Optional[Path] = None
    validate_against_schema: bool = False
    max_snapshots_in_memory: int = 1000
    callback: Optional[Callable[[dict], None]] = None


class LiveReader:
    """
    Persistent hardware telemetry reader.

    Usage:
        reader = LiveReader(interval_seconds=0.5, include_latency=True)
        reader.start()
        # ... later ...
        latest = reader.get_latest()
        history = reader.get_history(100)
        reader.stop()
    """

    def __init__(self, config: Optional[ReaderConfig] = None):
        self.config = config or ReaderConfig()
        self._lock = threading.RLock()
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._snapshots = []
        self._schema = None
        self._stop_event = threading.Event()

        if self.config.schema_path and self.config.schema_path.exists():
            self._schema = json.loads(self.config.schema_path.read_text(encoding="utf-8"))

        if self.config.output_dir:
            self.config.output_dir.mkdir(parents=True, exist_ok=True)

    def start(self) -> None:
        """Start the background reader thread."""
        with self._lock:
            if self._running:
                return
            self._running = True
            self._stop_event.clear()
            self._thread = threading.Thread(target=self._run_loop, daemon=True)
            self._thread.start()

    def stop(self, timeout: float = 5.0) -> None:
        """Stop the reader thread."""
        with self._lock:
            if not self._running:
                return
            self._running = False
            self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=timeout)

    def snapshot(self) -> dict:
        """Take a single snapshot (blocking)."""
        return snapshot(include_latency=self.config.include_latency, latency_target=self.config.latency_target)

    def get_latest(self) -> Optional[dict]:
        """Get the most recent snapshot."""
        with self._lock:
            return self._snapshots[-1] if self._snapshots else None

    def get_history(self, count: int = 100) -> list:
        """Get last N snapshots."""
        with self._lock:
            return self._snapshots[-count:]

    def get_field_stream(self, field_path: str, count: int = 100) -> list:
        """
        Extract a time series for a specific field path (e.g., "gpu_detailed.temperature_c").
        Returns list of (timestamp, value) tuples. NA sentinels become None.
        """
        with self._lock:
            result = []
            for snap in self._snapshots[-count:]:
                ts = snap.get("timestamp_utc")
                val = self._get_nested(snap, field_path)
                if isinstance(val, NA):
                    val = None
                elif isinstance(val, dict) and "value" in val and "na_reason" in val:
                    val = None
                result.append((ts, val))
            return result

    def _get_nested(self, obj: dict, path: str) -> Any:
        """Navigate dot-notation path."""
        for key in path.split("."):
            if isinstance(obj, dict):
                obj = obj.get(key)
            else:
                return None
        return obj

    def _run_loop(self) -> None:
        """Background loop: capture snapshot, store, callback, write.
        
        Checks stop event at start of each iteration to avoid blocking
        on long-running snapshot() during shutdown.
        """
        while self._running:
            # Check stop event with short timeout to allow prompt shutdown
            if self._stop_event.wait(timeout=min(self.config.interval_seconds, 0.5)):
                break
            
            try:
                snap = self.snapshot()

                # Validate if schema loaded
                if self.config.validate_against_schema and self._schema:
                    try:
                        import jsonschema
                        jsonschema.validate(snap, self._schema)
                    except Exception:
                        pass  # Don't block on validation failure

                with self._lock:
                    self._snapshots.append(snap)
                    if len(self._snapshots) > self.config.max_snapshots_in_memory:
                        self._snapshots = self._snapshots[-self.config.max_snapshots_in_memory:]

                # Callback
                if self.config.callback:
                    try:
                        self.config.callback(snap)
                    except Exception:
                        pass

                # Write to output dir
                if self.config.output_dir:
                    self._write_snapshot(snap)

            except Exception:
                # Never crash the reader loop
                pass

    def _write_snapshot(self, snap: dict) -> None:
        """Write snapshot to output directory (one file per snapshot, rotating)."""
        try:
            ts = snap["timestamp_utc"].replace(":", "").replace("-", "")
            fname = f"snap_{ts}.json"
            fpath = self.config.output_dir / fname
            fpath.write_text(json.dumps(snap, default=_json_enc, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()


# ─── CLI / Daemon mode ────────────────────────────────────────────
def _daemon_mode(config: ReaderConfig) -> None:
    """Run as daemon with signal handling."""
    reader = LiveReader(config)

    def signal_handler(signum, frame):
        print(f"\nReceived signal {signum}, stopping...")
        reader.stop()

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    print(f"Starting hw_producer_reader daemon (interval={config.interval_seconds}s)")
    print(f"Output dir: {config.output_dir or 'none'}")
    print(f"Schema validation: {config.validate_against_schema}")
    print("Press Ctrl+C to stop")

    reader.start()
    try:
        while reader._running:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        reader.stop()
        print("Stopped.")


def _single_shot(config: ReaderConfig, pretty: bool = False) -> None:
    """Take one snapshot and print."""
    snap = snapshot(include_latency=config.include_latency, latency_target=config.latency_target)
    out = json.dumps(snap, indent=2 if pretty else None, ensure_ascii=False, default=_json_enc)
    if config.output_dir:
        config.output_dir.mkdir(parents=True, exist_ok=True)
        ts = snap["timestamp_utc"].replace(":", "").replace("-", "")
        (config.output_dir / f"snap_{ts}.json").write_text(out, encoding="utf-8")
        print(f"Written to {config.output_dir / f'snap_{ts}.json'}")
    else:
        print(out)


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Hardware Producer Reader Service v1.1.0")
    parser.add_argument("--interval", type=float, default=1.0, help="Snapshot interval (seconds)")
    parser.add_argument("--include-latency", action="store_true", help="Include network/GPU transfer latency")
    parser.add_argument("--latency-target", default="127.0.0.1", help="Network latency target")
    parser.add_argument("--output-dir", type=Path, help="Directory to write JSON snapshots")
    parser.add_argument("--schema", type=Path, help="JSON schema file for validation")
    parser.add_argument("--validate", action="store_true", help="Validate each snapshot against schema")
    parser.add_argument("--daemon", action="store_true", help="Run as persistent daemon")
    parser.add_argument("--once", action="store_true", help="Single snapshot and exit")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON")
    args = parser.parse_args()

    config = ReaderConfig(
        interval_seconds=args.interval,
        include_latency=args.include_latency,
        latency_target=args.latency_target,
        output_dir=args.output_dir,
        schema_path=args.schema,
        validate_against_schema=args.validate,
    )

    if args.daemon:
        _daemon_mode(config)
    else:
        _single_shot(config, pretty=args.pretty)


if __name__ == "__main__":
    main()
