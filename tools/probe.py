#!/usr/bin/env python3
"""Check one Android TV Remote TCP endpoint on an authorized local network.

No application data is sent. This is a connectivity diagnostic, not a wake command.
"""
import argparse
import socket
import time
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Result:
    status: str
    elapsed_ms: int


def probe(host: str, timeout: float = 2.0) -> Result:
    """Attempt a TCP handshake on port 6465 and immediately close the socket."""
    start = time.monotonic()
    try:
        with socket.create_connection((host, 6465), timeout=timeout):
            status = "reachable"
    except ConnectionRefusedError:
        status = "refused"
    except TimeoutError:
        status = "timeout"
    except socket.gaierror:
        status = "name-resolution-error"
    except OSError:
        status = "network-error"
    return Result(status, round((time.monotonic() - start) * 1000))


def bounded_number(minimum, maximum, kind):
    def parse(value):
        try:
            number = kind(value)
        except ValueError as exc:
            raise argparse.ArgumentTypeError("expected a number") from exc
        if not minimum <= number <= maximum:
            raise argparse.ArgumentTypeError(f"expected {minimum} to {maximum}")
        return number
    return parse


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", help="TV's local IP address or hostname (your own network)")
    parser.add_argument("--timeout", type=bounded_number(0.1, 10.0, float), default=2.0,
                        help="connection timeout in seconds (default: 2)")
    parser.add_argument("--samples", type=bounded_number(1, 60, int), default=1,
                        help="number of samples (default: 1, maximum: 60)")
    parser.add_argument("--interval", type=bounded_number(1.0, 60.0, float), default=5.0,
                        help="seconds between samples (default: 5)")
    args = parser.parse_args(argv)
    any_reachable = False
    for i in range(args.samples):
        if i:
            time.sleep(args.interval)
        result = probe(args.host, args.timeout)
        any_reachable |= result.status == "reachable"
        # Do not print the hostname, IP address or raw exception.
        print(f"sample={i + 1} status={result.status} elapsed_ms={result.elapsed_ms}",
              flush=True)
    return 0 if any_reachable else 1


if __name__ == "__main__":
    raise SystemExit(main())
