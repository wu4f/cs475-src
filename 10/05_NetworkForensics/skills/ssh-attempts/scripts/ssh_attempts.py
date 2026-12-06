import argparse
import json
import subprocess
from pathlib import Path


def ssh_sources(capture: Path) -> list[str]:
    result = subprocess.run(
        [
            "tshark",
            "-n",
            "-r",
            str(capture.resolve()),
            "-Y",
            "tcp.dstport == 22 && tcp.flags.syn == 1 && tcp.flags.ack == 0",
            "-T",
            "fields",
            "-e",
            "ip.src",
            "-e",
            "ipv6.src",
            "-E",
            "occurrence=f",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    return sorted({address for line in result.stdout.splitlines() for address in line.split()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="List hosts attempting TCP connections to SSH port 22."
    )
    parser.add_argument("capture", type=Path, help="Path to a PCAP or PCAPNG file")
    args = parser.parse_args()
    try:
        print(json.dumps(ssh_sources(args.capture), indent=2))
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f"tshark failed: {exc.stderr.strip()}\n")
    except (OSError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"Cannot read SSH attempts: {exc}\n")
