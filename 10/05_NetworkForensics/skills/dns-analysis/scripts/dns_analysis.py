import argparse
import json
import subprocess
from pathlib import Path


def dns_names(capture: Path) -> list[str]:
    result = subprocess.run(
        [
            "tshark",
            "-n",
            "-r",
            str(capture.resolve()),
            "-Y",
            "dns",
            "-T",
            "fields",
            "-e",
            "dns.qry.name",
            "-E",
            "occurrence=a",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    return sorted({name for line in result.stdout.splitlines() for name in line.split(",") if name})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="List unique DNS question names in a saved trace.")
    parser.add_argument("capture", type=Path, help="Path to a PCAP or PCAPNG file")
    args = parser.parse_args()
    try:
        print(json.dumps(dns_names(args.capture), indent=2))
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f"tshark failed: {exc.stderr.strip()}\n")
    except (OSError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"Cannot read DNS names: {exc}\n")
