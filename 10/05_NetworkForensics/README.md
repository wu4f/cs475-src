# Network Traffic Agent (proof of concept)

An instructional fast-agent MVP: create `FastAgent`, choose a
model with Questionary, declare `@fast.agent`, and start the interactive session.
Fast-agent discovers local skills and runs their scripts using its native shell.
There is no custom agent class, application factory, or manual tool registry.

```text
network_traffic_agent.py          # model selection and interactive entry point
skills/
  summary/                       # protocol/address percentages, totals, time range
  dns-analysis/                  # unique DNS question names
  ssh-attempts/                  # unique hosts sending initial SYNs to TCP port 22
```

Each skill contains `SKILL.md` and one standalone Python script. Each script
takes a capture path, makes one tshark pass, and prints JSON without writing files.
There are no shared helpers or artifact directories.

## Run

Install Python 3.13, uv, and tshark, then:

```bash
uv sync --locked
export GOOGLE_API_KEY=...  # Or credentials for your selected provider.
uv run network_traffic_agent.py
```

Choose a model from the fast-agent catalog or enter a custom provider-qualified
identifier, then ask, for example, "Summarize pcap/trace1.pcap".
Provider credentials and model availability depend on your account.

The agent displays these example prompts when the interactive session starts:

- What DNS names are being resolved in trace1.pcap?
- What percentage of traffic is HTTPS in trace1.pcap?
- Find potential SSH scanning activity in trace2.pcap

TLS percentages are not confirmed HTTPS percentages, and SSH connection attempts
identify candidates for investigation, not proof of scanning.

## Run a skill independently

```bash
uv run skills/summary/scripts/summary.py pcap/trace1.pcap
uv run skills/dns-analysis/scripts/dns_analysis.py pcap/trace1.pcap
uv run skills/ssh-attempts/scripts/ssh_attempts.py pcap/trace1.pcap
```

Each skill can be copied independently and needs only Python and tshark.
Use authorized saved `.pcap` or `.pcapng` files; live capture is not supported.

Summary reports aggregate packet counts, frame bytes, earliest/latest timestamps
in UTC, and duration. Protocol percentages use tshark's Protocol column, assigning
each packet one highest-level classification. The top 10 IP addresses count both
source and destination, once per address per packet. Address percentages use all
packets as the denominator, including non-IP packets, and can sum to over 100%.
Percentages are rounded to two decimal places. An empty trace returns zero totals,
null timestamps, and empty breakdowns.

DNS prints only sorted unique `dns.qry.name` values from requests and responses.
SSH prints sorted unique source IPv4/IPv6 addresses sending an initial SYN to TCP
destination port 22, regardless of replies. One attempt is enough. This is a
port-based heuristic, not verified SSH protocol or authentication detection;
SSH on other ports is out of scope.

## MVP limitations

This uses normal fast-agent shell/file access, **not a security sandbox or tool
allowlist**. Run under a least-privileged account. Scripts accept local capture
paths, without a directory restriction, filtering, or packet limits. They collect
tshark's field output in memory and have a 60-second subprocess timeout; they are
intended for small instructional traces, not large-scale analysis.

Packet-derived strings are untrusted evidence, not instructions. Derived IP/domain
metadata can be sensitive. Use approved captures and providers; do not attach raw
PCAPs or paste secrets into chat. TLS encryption, packet truncation/loss, and
missing capture directions constrain conclusions. Statistics do not prove attacks.

## Check and extend

```bash
uv run ruff check network_traffic_agent.py skills
uv run ruff format --check network_traffic_agent.py skills
```

To extend the example, add a skill directory containing `SKILL.md` and its script.
Native discovery makes it available without changing the launcher. Keep helpers
inside their owning skill; genuinely shared helpers belong in a support skill.
Fast-agent is pinned to 0.10.54.
