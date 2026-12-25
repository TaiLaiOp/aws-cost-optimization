"""Measure the project's Apache homepage. Default target is localhost only.

python scripts/performance_test.py --port 8000 --output local.csv
For the approved demo use --ec2-demo CURRENT_IPV4 --phase warmup|main.
Only HTTP 200 responses containing the project markers count as successes.
"""
import argparse
import csv
import http.client
import ipaddress
import math
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

PHASES = {"warmup": (30, 1, 1), "main": (600, 5, 5)}
TIMEOUT = 5
MARKERS = (b"Cost Optimization Project", b"Student ID: 25110271")


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def request(host, port):
    """One GET, without redirects, retries, credentials or proxy settings."""
    connection = http.client.HTTPConnection(host, port, timeout=TIMEOUT)
    start = time.perf_counter()
    try:
        connection.request("GET", "/")
        response = connection.getresponse()
        body = response.read(65537)
        result = str(response.status)
        if response.status == 200 and (len(body) > 65536 or
                                       not all(marker in body for marker in MARKERS)):
            result = "unexpected_page"
    except TimeoutError:
        result = "timeout"
    except (OSError, http.client.HTTPException) as exc:
        result = type(exc).__name__
    finally:
        connection.close()
    return result, (time.perf_counter() - start) * 1000


def summarize(samples, elapsed):
    codes = Counter(code for code, _ in samples)
    times = sorted(ms for code, ms in samples if code == "200")
    total = len(samples)
    failures = total - len(times)
    # Nearest-rank p95, calculated over successful GETs only.
    stats = (times[0], mean(times), times[math.ceil(0.95 * len(times)) - 1],
             times[-1]) if times else (None,) * 4
    return dict(requests=total, successes=len(times), errors=failures,
                error_pct=round(100 * failures / total, 3) if total else None,
                elapsed_s=round(elapsed, 6),
                actual_rps=round(total / elapsed, 3) if elapsed > 0 else None,
                outcomes=" ".join(f"{k}:{v}" for k, v in sorted(codes.items())),
                **{key: round(value, 3) if value is not None else None
                   for key, value in zip(("min_ms", "avg_ms", "p95_ms", "max_ms"), stats)})


def measure(host, port, seconds, rate, workers):
    if not (0 < seconds <= 600 and 1 <= rate <= 5 and 1 <= workers <= 5):
        raise ValueError("Outside the approved measurement limits")
    samples, pending = [], set()
    failures = consecutive = peak = 0
    reason = "completed"
    start_utc = utc_now()
    start = time.perf_counter()
    end = start + seconds
    next_send = start
    budget = int(seconds * rate)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        while True:
            for future in [f for f in pending if f.done()]:
                pending.remove(future)
                code, ms = future.result()
                samples.append((code, ms))
                if code == "200":
                    consecutive = 0
                else:
                    failures += 1
                    consecutive += 1
                if code == "unexpected_page":
                    reason = "unexpected_page"
                elif reason == "completed" and (consecutive >= 3 or
                        (len(samples) >= 20 and failures / len(samples) >= 0.05)):
                    reason = "error_limit"
            now = time.perf_counter()
            if reason != "completed" or now >= end:
                break
            # Validate the first measured response before allowing concurrency.
            limit = workers if samples else 1
            if len(samples) == 1 and failures and not pending:
                reason = "first_request_failed"
                break
            if len(pending) >= limit or len(samples) + len(pending) >= budget:
                delay = end - now
            elif now < next_send:
                delay = min(next_send, end) - now
            else:
                pending.add(pool.submit(request, host, port))
                peak = max(peak, len(pending))
                next_send = now + 1 / rate
                continue
            if pending:
                wait(pending, timeout=delay, return_when=FIRST_COMPLETED)
            else:
                time.sleep(delay)
        # Count outstanding requests even when the error threshold stopped dispatch.
        samples.extend(f.result() for f in pending)
    elapsed = time.perf_counter() - start
    return dict(start_utc=start_utc, end_utc=utc_now(), duration_target_s=seconds,
                target_rps=rate, concurrency_limit=workers, peak_inflight=peak,
                stop_reason=reason, **summarize(samples, elapsed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=PHASES, default="warmup")
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--port", type=int, default=8000, help="Localhost port")
    target.add_argument("--ec2-demo", type=ipaddress.IPv4Address, help="Approved EC2 public IPv4")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    host, port, source = "127.0.0.1", args.port, "localhost"
    if not 1 <= port <= 65535:
        parser.error("Invalid port")
    if args.ec2_demo is not None:
        if not args.ec2_demo.is_global or args.ec2_demo.is_multicast:
            parser.error("Expected the public IPv4 of the EC2 demo")
        host, port, source = str(args.ec2_demo), 80, "ec2-demo"
    if args.output.exists():
        parser.error("Choose a new CSV filename")
    result = dict(source=source, phase=args.phase, **measure(host, port, *PHASES[args.phase]))
    with args.output.open("x", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=result)
        writer.writeheader()
        writer.writerow(result)
    print(result)
    return int(result["stop_reason"] != "completed" or result["errors"] > 0)


if __name__ == "__main__":
    raise SystemExit(main())
