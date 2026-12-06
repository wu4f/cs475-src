import argparse
import csv
import io
import json
import subprocess
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path


def summarize(capture: Path) -> dict:
    fields = [
        "frame.time_epoch",
        "frame.len",
        "_ws.col.Protocol",
        "ip.src",
        "ip.dst",
        "ipv6.src",
        "ipv6.dst",
    ]
    result = subprocess.run(
        [
            "tshark",
            "-n",
            "-r",
            str(capture.resolve()),
            "-T",
            "fields",
            *[argument for field in fields for argument in ("-e", field)],
            "-E",
            "occurrence=f",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    protocols, addresses = Counter(), Counter()
    packets = byte_count = 0
    start = end = None
    for timestamp, length, protocol, src, dst, src6, dst6 in csv.reader(
        io.StringIO(result.stdout), delimiter="\t"
    ):
        packets += 1
        byte_count += int(length)
        time = float(timestamp)
        start = time if start is None else min(start, time)
        end = time if end is None else max(end, time)
        protocols[protocol] += 1
        addresses.update({address for address in (src, dst, src6, dst6) if address})

    return {
        "packets": packets,
        "bytes": byte_count,
        "start_time": datetime.fromtimestamp(start, UTC).isoformat() if start is not None else None,
        "end_time": datetime.fromtimestamp(end, UTC).isoformat() if end is not None else None,
        "duration_seconds": round(end - start, 6) if start is not None else 0,
        "protocols": [
            {"protocol": protocol, "packets": count, "percent": round(100 * count / packets, 2)}
            for protocol, count in protocols.most_common()
        ],
        "top_addresses": [
            {"address": address, "packets": count, "percent": round(100 * count / packets, 2)}
            for address, count in addresses.most_common(10)
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Summarize protocols and top IP addresses in a trace."
    )
    parser.add_argument("capture", type=Path, help="Path to a PCAP or PCAPNG file")
    args = parser.parse_args()
    try:
        print(json.dumps(summarize(args.capture), indent=2))
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f"tshark failed: {exc.stderr.strip()}\n")
    except (OSError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"Cannot summarize trace: {exc}\n")
