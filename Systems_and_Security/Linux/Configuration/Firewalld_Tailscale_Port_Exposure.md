---
tags:
  - firewalld
  - tailscale
  - network
  - linux
created: 2026-12-06
---
# firewalld + Tailscale: exposing a LAN service, and refused-vs-timeout

## Diagnose before fixing

- **`Connection refused`** = nothing listening at that IP:port (wrong IP, or service down) — **not** a firewall problem. A **timeout** = firewall silently dropping.
- Check the listening interface first: `ss -ltn | grep 8790`.

## Fix (firewalld, Fedora/EndeavourOS-style)

```bash
sudo firewall-cmd --permanent --zone=trusted --add-interface=tailscale0
sudo firewall-cmd --reload
# narrower alternative:
sudo firewall-cmd --permanent --zone=trusted \
  --add-rich-rule='rule family=ipv4 port port=8790 protocol=tcp accept'
```

## Tailscale caveat

`100.x` CGNAT addresses are **reassigned when a device re-registers** (logout/re-auth) — never hardcode them; get the current IP with `tailscale ip`. (Corrects the "IP stable" claim in [[Systems_and_Security/Linux/System_and_Hardware/ip addr]].)

Related service hardening: a DSH plugin binding `0.0.0.0` relies on token + firewalld as the guard — [[AI/Dsh_Phone_Approval_App]].

> Source: DSH conversation "Android Agent Permission Approval App" (2026-10-26)
