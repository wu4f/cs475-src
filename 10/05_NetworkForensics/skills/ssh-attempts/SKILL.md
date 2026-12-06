---
name: ssh-attempts
description: List unique hosts attempting TCP connections to SSH port 22 in a saved trace.
---

# SSH connection attempts

```bash
uv run skills/ssh-attempts/scripts/ssh_attempts.py pcap/trace1.pcap
```

The script makes one tshark pass, selecting initial SYNs to TCP destination
port 22. It prints a sorted JSON list of unique source IPv4/IPv6 addresses.
One attempt is enough; retransmissions and repeated attempts do not duplicate
a host. Both successful and unanswered attempts are included.

An empty list means no matching SYNs were observed. This identifies attempts
to the conventional SSH port, not verified SSH sessions, authentication attempts,
or malicious activity. SSH on other ports is not detected.

The script needs only Python and tshark. Like the DNS script, it writes no
artifacts and has no shared-code dependency.
