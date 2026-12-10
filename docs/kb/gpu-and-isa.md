# GPU Generations, ISA Encodings, and Driver Gotchas

## GPU, ISA, and Metal family map

Sources: `aurora-silicon/mesa` `src/asahi/lib/agx_chip.h` and `agx_chip.c`, `aurora-silicon/linux` `drivers/gpu/drm/asahi/hw/*.rs` and `arch/arm64/boot/dts/apple/*.dts` (verified 2026-12-01).

| SoC | Product family | GPU G-code | Mesa ISA / encoding | Metal family | CS / HAL | Descriptors / samplers | Submission |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `T8103` | M1 | `G13G` | `AGX2` | `Apple7` | `AGX2` | Gen7 / Gen4 | Classic |
| `T6000` / `T6001` / `T6002` | M1 Pro / Max / Ultra | `G13S` / `G13C` / `G13D` (`G13X`) | `AGX2` | `Apple7` | `AGX2` | Gen7 / Gen4 | Classic |
| `T8112` | M2 | `G14G` | `AGX2` | `Apple8` | `AGX2` | Gen8 / Gen4 | Classic |
| `T6020` / `T6021` / `T6022` | M2 Pro / Max / Ultra | `G14S` / `G14C` / `G14D` (`G14X`) | `AGX2` | `Apple8` | `AGX2` | Gen8 / Gen4 | Classic |
| `T8122` | M3 | `G15G` | `AGX3` / `AGX3B` (v0) | `Apple9` | `G15` | Gen9 / Gen4 | Classic |
| `T6030` / `T6031` / `T6034` / `T6032` | M3 Pro / Max / Ultra | `G15S` / `G15C` / `G15D` | `AGX3` / `AGX3B` (v0) | `Apple9` | `G15` | Gen9 / Gen4 | Classic |
| `T8132` | M4 | `G16G` | `AGX3` / `AGX3B` (v0) | `Apple9` | `HAL200` | Gen9 / Gen4-HAL200 | Classic |
| `T6040` / `T6041` | M4 Pro / Max | `G16S` / `G16C` (uses `G17P` ABI) | `AGX3` / `AGX3B` (v0) | `Apple9` | `HAL200` | Gen9 / Gen4-HAL200 | Dual |
| `T8140` | A18 Pro (MacBook Neo) | `G17P` | `AGX3` / `AGX3B` (v0) | `Apple9` | `HAL200` | Gen9 / Gen4-HAL200 | Dual |
| `T8142` | M5 | `G17G` | `AGX3` / `AGX3C` (v1) | `Apple10` | `HAL300` | Gen10 / Gen5 | SKSM |
| `T6050` (2 / 4 / 8 clusters) | M5 Pro / Max / Ultra | `G17S` / `G17C` / `G17D` | `AGX3` / `AGX3C` (v1) | `Apple10` | `HAL300` | Gen10 / Gen5 | SKSM |
| `T8152` | M6 | `G18G` | `AGX3` / `AGX3D` (v2) | `Apple11` | `HAL300` | Gen10 / Gen5 | SKSM |

## Architecture and runtime facts

- **`G16S`/`G16C` share firmware ABI with `G17P`:** on the G17 kernel runtime (`HAL200`), Mesa `agx_chip_from_identity()` maps `T6040` (`G16S`, 2 clusters), `T6041` (`G16C`, 4 clusters), and `T8140` (`G17P`, 1 cluster) to `AGX_CHIP_G17P`; encoding gates are exact, but cluster/core/cache/clock tuning must check hardware properties or test across members (Mesa `agx_chip.h`; 2026-12-01).
- **Variant letter is load-bearing:** `G15P` (A16 phone) is `AGX2` while Mac `G15*` are `AGX3B`, and `G17P` (`AGX3B`, `HAL200`) differs from `G17G` (`AGX3C`, `HAL300`); never infer ISA from the numeric generation alone (Mesa `agx_chip.h`; 2026-12-01).
- **`G15G` scheduling stalls:** M3 base (`G15G`) shares the `AGX3B` encoding table with all variant-0 chips (`G15*`/`G16*`/`G17P`) but uniquely requires explicit compiler scheduling stalls (`AGX_QUIRK_SCHEDULING_STALLS`) (Mesa `agx_chip.c`; 2026-12-01).
- **Borealis driver naming:** Aurora's Vulkan driver is **Borealis**; `src/asahi/` and `DRM_ASAHI_*` remain where shared with upstream/UAPI until the rename lands (`aurora-silicon/mesa#591`; 2026-11-26).
- **M3 `G15G` on 27.2 uses the shared `g16` kernel backend:** `linux#3163` + `mesa#1076` run `T8122` on the unified native contract (required same-phandle `pagetables-l2` alias, ADT low-peak limiter enabled, 3-page root slot 1, and unified Mesa ABI admission) (`linux#3163`, `mesa#1076`; 2026-11-26).
- **`[STALE]` M3 `G15G` standalone 27.2 lab runtime (`linux#2781`):** never merged; superseded by `linux#3163` + `mesa#1076` on the shared `g16` backend (`linux#3163`, `mesa#1076`; 2026-11-26).
- **`[STALE]` Per-chip opt-in for `VK_KHR_cooperative_matrix` (`ASAHI_AGX3B_COOPERATIVE_MATRIX=1`):** superseded; cooperative matrix is ISA-selected and default-on across `AGX3B` (including `G17P`, plus `VK_KHR_shader_bfloat16` via `mesa#350`) and M5 (Mesa `aurora-wip` `b4f154fa`; 2026-11-16).
- **M3 GPU handoff on 27.2:** aura hands the `T8122` GPU to Linux on the 27.2 firmware (`aura#448`; 2026-11-22).
- **Match firmware layouts to the firmware family, not the protocol donor:** `G15G` hard-faulted on out-of-bounds shader writes (GB6 Vulkan) while M4 and M4 Pro passed, because its firmware globals used `G16G`'s layout instead of the G15 family's (`linux#3173`; 2026-11-25).
- **`G17` busy-run DVFS must be tracked per execution context:** a GPU-wide busy run resets on interleaved short commands from a second client and locks a busy client at low pstate; per-client tracking fixes it (`linux#2607`, commit `901f8cd1`; 2026-11-22).
- **`G17` timestamp domains:** GPU firmware timestamps tick at 24 MHz while CPU `cntvct` ticks at 1 GHz on `T6040`/`T8140`; always convert via `cntfrq` before comparing intervals (`linux#2607`; 2026-11-22).
- **`G13S` concurrent VA-0 faults and firmware crashes:** VA-0 faults under concurrent layered blits were caused by growing a TVB buffer while scenes were in flight (fixed by idle-queue upfront sizing in `linux#2468`); separate firmware crashes after `DestroyContext` happened because firmware continued reading retired queue info until the next stats `PowerOff` (fixed in `linux#2579`, freeing context data at ack and holding only queue structs until `PowerOff`) (`linux#2468`, `linux#2579`; 2026-11-21).
- **Never drain deferred BO cleanup synchronously in GEM close:** draining deferred BO cleanup in `drop_mappings_now()` caused intermittent `G13S` firmware data aborts because GEM close is not firmware-quiescent (reverted in `linux#1885`, `5b36eff4`; 2026-11-14).
- **Native-GL `LowerVa` render-pool wedge is `G17`-only:** `G13`/`G14` run the legacy pool path and do not reproduce it; they also lack `g17` `capacity` debugfs — use generation-independent sysfs `/sys/devices/platform/soc/*.gpu/gpu_memory` (hardware trace `20261115-refwedge40`; 2026-11-15).
- **GPU `Tg*` hwmon `ENODATA` at idle is intentional:** when the GPU is powered off, SMC reports sub-10 C placeholders that DT `apple,no-data-below-millicelsius = <10000>` gates as `ENODATA`; verify under GPU load before reporting sensor breakage (`linux#2003` fixed `T8112` `apple,soc-die-keys` ungated GPU keys; 2026-11-16).
- **Fanless thermal behaviour under CTS/soak:** `T8140` (`J700`) reaches ~113 C under parallel `deqp -j4` (duty-cycle/interleave A/B arms), while `T8112` (`J413`) holds flat ALU throughput for 21.5 min at ~8.5 W GPU / ~89 C SoC die without throttling (hardware trace `20261118-gpusoak-m2`; 2026-11-18).
- **Mesa fork GitHub CI does not report PR status:** verify `aurora-silicon/mesa` PRs with clean builds and hardware rows rather than waiting for GitHub Actions status checks (repo workflow state; 2026-11-16).

## G14 (M2) firmware 27.2 runtime

- **G14 27.2 bring-up order:** compute landed in `linux#2544` and render in `linux#3031`; aura publishes the G14G 27.2 handoff for a kernel-started image (`aura#402`) (`linux#2544`, `linux#3031`, `aura#402`; 2026-11-24).
- **Sub-2 s firmware timeouts with no fault:** they came from the 27.2 runtime leaving the firmware progress checks and compute watchdog unset (`linux#3055`; 2026-11-24).
- **Per-client recovery:** since `linux#3041` firmware-reported timeouts and faults are recovered per client; before it any timeout killed the GPU for the rest of the boot. A silent stall that the firmware never reports still fails all clients (`linux#3041`; 2026-11-27).
- **Full performance-state range:** `linux#3075` opened the full range, caused intermittent whole-GPU hangs under load and was reverted the same day by `linux#3091`; `linux#3162` restored the full range by giving the firmware its power data, which fixed those clock-raise hangs (`linux#3075`, `linux#3091`, `linux#3162`; 2026-11-25).
- **Open: silent stall under sustained heavy compute on `J473`:** separate from the clock-raise hangs fixed by `linux#3162`; the firmware reports nothing, so `linux#3041` cannot recover it (hardware observation; 2026-11-26).
- **Command-slot reuse crash:** a GB6 Vulkan firmware crash and a rare "command pool stalled" came from reusing a command slot the firmware still read; fixed with two buffers per slot (`linux#3182`; 2026-11-26).
- **GPU power domain held across s2idle:** `linux#2715` holds `ps_gfx` through s2idle on every SoC where it is not already always-on or sleep-retained (including `J413` and `J473`); before it, s2idle with the G14 27.2 runtime bound reset the Mac. The earlier J413-only DT approach (`linux#2614`) was closed unmerged (`linux#2715`; 2026-11-26).
- **GNOME selects the GPU by itself on `J473`:** Mesa kmsro pairs simpledrm `card0` with the GPU render node; no environment variables are needed (hardware observation; 2026-11-24).

## GPU test-row gotchas

- **A dead GPU runtime falls back to software rendering silently:** after a GPU runtime failure (e.g. a firmware timeout on a kernel without per-client recovery), new processes get Mesa software rendering with no error; check `eglinfo -B -p surfaceless` before trusting GL CTS or piglit numbers (hardware observation; 2026-11-24).
- **On a render or compute hang, read the GPU fault register first:** check it in the timeout path before suspecting firmware sequencing; on `J473` a stalled MMU fault blocked every later completion with no firmware fault event (hardware observation; 2026-11-24).
- **Intermittent GPU hangs need multi-boot soaks:** one or two passing runs prove nothing (the gate used was GB6 x8 per boot over 2+ boots). When a "new" hang appears, A/B the most recently merged GPU change first (`linux#3075` reverted by `linux#3091`; 2026-11-26).
- **Diagnose "write unmapped" GPU faults with BO dumps:** `ASAHI_MESA_DEBUG=bodumpverbose,sync` shows the fault VA against live BO spans (hardware observation; 2026-11-25).
- **A repeated module option stops the Rust GPU module from loading:** the same option twice in `/etc/modprobe.d` makes it refuse to load with no udev log (only a manual `modprobe` shows "invalid for parameter"); the symptom is a missing render node (hardware observation; 2026-11-23).
