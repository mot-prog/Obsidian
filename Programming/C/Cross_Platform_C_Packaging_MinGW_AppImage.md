---
tags:
  - c
  - makefile
  - build
  - packaging
created: 2026-12-01
---
# Shipping One C/SDL2 Project to Windows and Linux: MinGW Cross-Build + AppImage

A Linux machine can produce both a self-contained Windows `.exe` and a Linux AppImage for the same C sources — the trick is that SDL2 exists as *native libraries on both ABIs*, so only the toolchain and the bundling step change.

## Windows: cross-compilation with MinGW-w64

From the root `Makefile` (SpaceInvaders):

- compile with `x86_64-w64-mingw32-gcc`, linking the **MinGW-built SDL2 libs** (`-lmingw32 -lSDL2main -lSDL2` from the mingw-w64-x86_64 SDL2 package) — never the Linux `.so`s;
- resources: a generated `ressources.rc` (icon/version info) compiled by `windres -i ressources.rc -o res.o` and linked like any object;
- SDL2 is a DLL on Windows → the release zip copies `SDL2.dll` next to the `.exe` (`cp` in the `windows` target).

## Linux: AppImage with linuxdeploy

- `linuxdeploy` assembles an `AppDir`: binary in `usr/bin`, libs gathered into `usr/lib`, `.desktop` + icon generated;
- a **custom AppRun** is the interesting part: it `cd`s to `usr/bin` (the game loads sprite/bitmaps by relative path), exports `LD_LIBRARY_PATH="$APPDIR/usr/lib"`, then `exec`s the binary;
- `NO_STRIP=1` keeps debug symbols in the bundle.
- Result: one executable file that runs on any mainstream distro — verified working (`[x] AppImage` on the project roadmap).

## The Makefile engineering underneath

Both targets sit on a correct incremental build:

```make
CFLAGS += -MMD -MP        # emit .d files, tolerate deleted headers
-include $(wildcard build/*.d)
```

so header changes rebuild the right objects, and the graphics layer is a convenience static library built with `ar rs libgraph.a …` linked by the game.

> [!note] Why this is a real skill
> School projects stop at "it compiles here". Cross-compilation forces you to understand ABI (which lib variant, which import library), resource compilation (`windres`), and runtime loader paths on both platforms — each of those was a distinct failure to debug.

## Applied in

- **`SpaceInvaders`** (github.com/mot-prog/SpaceInvaders): root `Makefile` (`windows`, `appimage` targets) + `src/Makefile` (`-MMD -MP`). Tooling background: [[Programming/C/Build_and_Debug/Makefile]].
