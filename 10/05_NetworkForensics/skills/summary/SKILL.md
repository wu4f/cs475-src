---
name: summary
description: Show protocol and top IP address percentages, total packets and bytes, and the time range of a saved trace.
---

# Traffic summary

Run the standalone script with a saved capture path:

```bash
uv run skills/summary/scripts/summary.py pcap/trace1.pcap
```

The script makes one tshark pass and prints JSON. It writes no files.

- `packets` and `bytes` are totals for the whole trace. Bytes are frame lengths,
  not application payload or capture-file size.
- `start_time` and `end_time` are the earliest/latest packet timestamps in UTC;
  `duration_seconds` is their difference. An empty trace has null timestamps.
- `protocols` lists packet counts and percentages using tshark's Protocol column:
  one highest-level classification per packet, not overlapping protocol layers.
- `top_addresses` lists the top 10 source or destination IPv4/IPv6 addresses by
  packets. Each address counts at most once per packet. Percentages use all
  trace packets, including non-IP packets, as the denominator. Because a packet
  can contain both endpoints, address percentages may sum to more than 100%.

Percentages are rounded to two decimal places. Report limitations and script
errors; these statistics do not establish malicious activity.
