# Aurora Silicon Technical Knowledge Base

Shared, public, versioned hardware and platform reference for human contributors and agents. Cross-reference the relevant page before editing code, writing devicetrees, or planning hardware rows so work starts from current ground truth rather than stale context.

## Index

| File | Scope |
| --- | --- |
| [`gpu-and-isa.md`](gpu-and-isa.md) | SoC/board to GPU G-code, Mesa ISA (`AGX2`/`AGX3B`/`3C`/`3D`), Metal family (`Apple7`..`11`), firmware ABI sharing (`G16S`/`G16C` = `G17P`), G14 27.2 runtime history, GPU runtime/driver and test-row gotchas. |
| [`boards-and-socs.md`](boards-and-socs.md) | SoC T-codes to J/K-code Mac boards (from `aurora-silicon/linux` DTS), panel geometries, and per-board hardware quirks. |
| [`boot-dt-firmware.md`](boot-dt-firmware.md) | Stage 1/2 composition, vital size limit, DTB freshness, full-capability DT rule, 27.2 firmware stub/IPSW rules, SEP/xART, 1TR, recovery, kernel and module build/DT-check traps, aura-try trials, GRUB/kernel-install, KIS console, stub and startup disk, SELinux rescue, SPTM-virt guests, and installer build/test traps. |
| [`display-and-compositor.md`](display-and-compositor.md) | DCP colour management (CTM-only, WindowServer VCGT), async page-flip status, DPAV/DDC-CI endpoints, T8112 PMP-owned DISP clock, T6050 external display/DART, and Mutter refresh/pacing. |
| [`media-ane-audio.md`](media-ane-audio.md) | ANE per-SoC firmware/CLPC/suspend facts, AVD codec/buffer/refusal rules, AVE probe/DART/GStreamer quirks, SIO DP-audio behaviour, and `speakerguardd` v2 constraints. |
| [`pcie-usb-power.md`](pcie-usb-power.md) | PCIe BAR `dc zva` SError, tunnel DART widths, eGPU link/placement gotchas, ATC/USB/Type-C/USB4 sleep, PMP/CLPC/power modes, AOP, MT7932, Touch ID, and CTS/KMS test gotchas. |

## Entry format and rules

- **One fact per bullet or table row**, ending with its **source** (repo file, PR, commit, ADT/DT, or public trace) and **date** (`YYYY-MM-DD`).
- **Mark stale entries** with `[STALE]` plus what superseded them and when; never silently leave outdated assumptions unmarked.
- **Public, non-tainted material only** ([`policy/ip-and-tainted-data.md`](../../policy/ip-and-tainted-data.md)):
  - **Allowed:** ADT/DT hardware facts, clean-room driver/interface descriptions, our own measurements, traces, and verified bug/fix behaviours.
  - **Excluded:** Apple code, disassembly, copied strings, firmware blobs, tuning tables, anything from private `tainted/` stores, serial numbers/ECIDs/UDIDs, credentials, personal data, and per-device "what works" user articles.
- **Naming:** refer to Aurora's Vulkan driver as **Borealis** in prose ([`pre-pr-checklist.md`](../../pre-pr-checklist.md#naming-hard)).
- **Updates:** land corrections and newly verified hardware facts by PR here as soon as they are confirmed on hardware or merged.
