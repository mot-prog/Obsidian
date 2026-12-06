---
tags:
  - ssh
  - linux
  - troubleshooting
created: 2026-12-06
---
# ssh: "Bad owner or permissions" on systemd-ssh-proxy conf

Since ~2026-11-13 every `ssh` on this Arch machine errors:

```
Bad owner or permissions on /etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf
```

Root cause: a **pacman update** converted that file from a regular root-owned file into a **symlink owned by `nobody`** → OpenSSH refuses to read the whole ssh_config. Fix (`-h` matters — it acts on the symlink itself):

```bash
sudo chown -h root:root /etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf
```

One-off workaround without root: `ssh -F /dev/null …` (skip the system ssh_config entirely).

While SSH remotes stall, public GitHub repos can still be cloned over HTTPS: `git clone https://github.com/<user>/<repo>`.

> Source: DSH conversation "Edit README for Learning Content" (2026-10-25)
