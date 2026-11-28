# Local wiki — everything I've learned

My personal Obsidian vault. It collects the notes I take in two places:

- 🎓 **School** — engineering school courses (Polytech Lille, computer science & electronics track, French cycle: S5–S6 = M1, S7 = M2, currently in progress)
- 📚 **Self-study** — things I learn on my own: Linux, networking, C, security, electronics, tools

Notes are mixed French and English.

> The `Polytech/` folder is a **git submodule** ([mot-prog/Polytech](https://github.com/mot-prog/Polytech)).
> Clone everything with `git clone --recursive`.

---

## 🎓 School — `Polytech/`

### PEIP (integrated preparatory years)
- `peip/` — preparatory cycle index.

### S5 (3rd year, semester 5)
- **C programming** (`C/`) — C language, microcontroller/Arduino exercises, 2025 exam retake work (`horloge_dog` project).
- **Databases** (`bdd/`) — SQL/database TPs and deliveries.
- **KiCad** — PCB design.
- **SCL** — technical report writing (LaTeX reports).

### S6 (3rd year, semester 6)
- **CAO — Capteurs & Amplificateurs Opérationnels** — sensors, op-amps, signal conditioning circuits, feedback, op-amp applications.
- **CN — Culture Numérique** — digital literacy: OSINT TPs (geolocating people from images/videos), personal-data protection.
- **Communication** — interview techniques, communication tools.
- **Compilation** — the compilation chain, static/dynamic libraries, Makefiles.
- **EG — Électronique Générale** — output impedance, Bode plots, common-emitter amplifiers, datasheets, bench TPs.
- **OS — Operating Systems** — OS intro, storage & RAID, TPs.
- **Prog SE (PSE)** — systems & embedded programming, USB connectors, code ordering.
- **Projet Entreprise** — company project.
- **SDA** — advanced dynamic data structures in C: manual `alloc`, linked lists, trees (CMake builds).
- **SD** — C programming support: debugging with GDB (arrays, sorting bugs).
- **up — Microprocessors** — memory & processors: ELF files, addresses & registers, memory managers, virtual memory & paging, the stack.

### S7 (4th year / M2, current)
- **CLO** — object-oriented software design in Java: classes, collections, exceptions, abstraction.
- **IF** — fundamental computer science: finite automata, formal languages.
- **IR** — research methodology: inductivism, falsifiability, logic and epistemology.
- **OS** — processes, signals, IPC, threads.
- **Prog, digital circuits & security** — logic function implementation, µP vs FPGA.
- **Réseaux (Networks)** — IP, TCP/UDP, VLAN, subnetworking, IP network security.

---

## 📚 Self-study

### Programming — `Programming/`
- **C build & debug toolchain**: Makefiles, GDB, Valgrind, VS Code IntelliSense, compilation.
- **C standard library reference**: notes on `stdio`/`string` functions (`fopen`, `fgets`, `strtok`, `sscanf`, …).
- **Python**: repairing a broken venv using `uv`.

### Systems & security — `Systems_and_Security/`
- **Linux (Arch / EndeavourOS)**: system architecture, AUR & packaging, shell config (zsh, bash, SSH), CLI cheat sheet, file/text tools (`sed`, `cut`, `diff`, `ln`…), processes (`top`, bg/fg), hardware (USB, NVMe/SSD wear, RAID).
- **Security & forensics**: `binwalk`, `photorec`, steganography, OSINT geolocation, `traceroute`.
- **Networking**: OSI model, TCP/IP, UDP, DNS, ICMP, ARP, MAC/IP addresses, proxies & application gateways, digital tracing.
- **Android**: system config, debloating.

### Electronics — `Electronique/`
- Op-amps, sensors & signal conditioning, common-emitter transistor stage.

### AI — `AI/`
- Installing and running a local LLM (ling 3.0 tiny).

### Workflow & tools — `Workflow_and_Tools/`
- Git recipes: `commit --amend`, `reset`, `restore`, `rm -r`, submodules, force-push, remotes, upstream…
- Excalidraw usage, mobile note-taking, PC setup & sync architecture, Blender on NVIDIA PRIME.

### Shell scripts — `Scripts/`
- Personal utility scripts: `define`, `spell`, `translate`.

### Diagrams — `Excalidraw/`
- Hand-drawn diagrams: OSI model, IP addressing & subnetworks, VLAN, proxies, packet analysis, logic gates.

### GitHub Analysis — `GitHub_Analysis/`
- Structured retrospective of my [GitHub account](https://github.com/mot-prog) (2026-11-28): what each project proves I learned, skill clusters, growth trajectory — based on full clones, not just READMEs.

### Cheat sheets
- `Obsidian_CheatList.md` — Obsidian syntax & workflow.
- `Latex_Cheatlist.md` — LaTeX commands.

### Personal — `Polytech/Personal/`
- Side projects (space-invaders app, autoclicker, Bioteos), Chinese language notes, cryptography, interviews & soft skills, work experience.

---

## Repo layout

| Folder | What's inside |
| --- | --- |
| `Polytech/` | School notes by semester (git submodule) |
| `Programming/` | C, Python — language & tooling notes |
| `Systems_and_Security/` | Linux, networking, forensics, Android |
| `Electronique/` | Analog electronics |
| `AI/` | Local LLM experiments |
| `Workflow_and_Tools/` | Git, Obsidian, machine setup |
| `GitHub_Analysis/` | Retrospective analysis of my GitHub projects |
| `Scripts/` | Utility shell scripts |
| `Excalidraw/` | Diagrams |

Open this folder as an **Obsidian vault** to browse it with wikilinks, the Waypoint-generated indexes, and the Excalidraw canvases.
