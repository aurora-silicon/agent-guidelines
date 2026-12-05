# SoC, Board (J/K-Code), and Per-Board Hardware Facts

## SoC to board code map

Source: `aurora-silicon/linux` `arch/arm64/boot/dts/apple/*.dts` `model` strings (verified 2026-12-01). Look up any board's exact model string directly in `arch/arm64/boot/dts/apple/<soc>-<board>.dts`.

| SoC | Chip | GPU | Boards (J/K-codes) |
| --- | --- | --- | --- |
| `T8103` | M1 | `G13G` | `j274` (mini), `j293` (MBP 13"), `j313` (MBA 13"), `j456` (iMac 4-port), `j457` (iMac 2-port) |
| `T6000` / `T6001` / `T6002` | M1 Pro / Max / Ultra | `G13S` / `G13C` / `G13D` | `j314s`/`j316s` (MBP 14/16"), `j314c`/`j316c` (MBP 14/16"), `j375c`/`j375d` (Studio) |
| `T8112` | M2 | `G14G` | `j413` (MBA 13", 2560x1664), `j415` (MBA 15"), `j473` (mini), `j493` (MBP 13") |
| `T6020` / `T6021` / `T6022` | M2 Pro / Max / Ultra | `G14S` / `G14C` / `G14D` | `j414s`/`j416s` (MBP), `j474s` (mini), `j414c`/`j416c` (MBP), `j475c`/`j475d` (Studio), `j180d` (Mac Pro) |
| `T8122` | M3 | `G15G` | `j433`/`j434` (iMac 2/4-port), `j504` (MBP 14"), `j613` (MBA 13"), `j615` (MBA 15", 2880x1864) |
| `T6030` / `T6031` / `T6034` / `T6032` | M3 Pro / Max / Ultra | `G15S` / `G15C` / `G15D` | `j514s`/`j516s`, `j514c`/`j516c` (16-core), `j514m`/`j516m` (14-core), `j575d` (Studio) |
| `T8132` | M4 | `G16G` | `j604` (MBP 14"), `j623`/`j624` (iMac), `j713` (MBA 13", 2560x1664), `j715` (MBA 15"), `j773g` (mini) |
| `T6040` / `T6041` | M4 Pro / Max | `G16S` / `G16C` (`G17P` ABI) | `j614s`/`j616s` (MBP 14/16", `j616s` 3456x2234 XDR), `j773s` (mini), `j614c`/`j616c` (MBP), `j575c` (Studio) |
| `T8140` | A18 Pro | `G17P` | `j700` (MacBook Neo, 13", 2408x1506) |
| `T8142` | M5 | `G17G` | `j704` (MBP 14"), `j813` (MBA 13"), `j815` (MBA 15") |
| `T6050` | M5 Pro / Max / Ultra | `G17S` / `G17C` / `G17D` | `j714s`/`j716s` (MBP Pro, `j714s` 3024x1964), `j714c`/`j716c` (MBP Max), `j775c`/`j775d` (Studio), `j873s` (mini), `k114s`/`k116s`/`k114c`/`k116c` (MBP 14/16" PROLED XDR OLED touch) |
| `T8152` | M6 | `G18G` | `j804` (MBP), `j833ct` (iMac), `j873g` (mini) |

## Cross-board hardware facts and quirks

- **`J714s` vs `K114s` (M5 Pro 14"):** `J714s` is the non-touch Mini-LED 14" M5 Pro (`3024x1964`), whereas `K114s`/`K114c` (14") and `K116s`/`K116c` (16") are the PROLED OLED touch models (`linux` `t6050-*.dts`; 2026-11-27).
- **`T6040` (`J616s`) base DT is already upstream:** mainline Linux already carries a base `T6040`/`J616s` DT; check upstream before submitting duplicate base DT nodes (upstream audit; 2026-11-23).
- **`DP855` TCON downstream TMP103 bus:** `i2c-dp855` binds on `T8112` (`J413`) and `T6040` (`J616s`), but its downstream TMP103 sensor bus stays disabled because the TCON refuses access while the panel is on (ack 3) and reads zero while off (hardware trace `20261116-stalehw`; 2026-11-16).
- **Stockholm NFC exposes no `/sys/class/nfc` by design:** `apple-stockholm` binds and parks the controller off on Mac boards because Mac hardware exposes only the secure element, not an RF reader (`linux#1621`, hardware trace `20261116-stalehw`; 2026-11-16).
- **SIO AES hardware crypto:** `ecb`/`cbc`/`ctr-aes-apple-sio` passes kernel `testmgr` at priority 150 across `T6000`, `T8112` (rev 3), `T6040`, and `T8140` (rev 5, 42-bit DMA) (`linux#1572`, `#1622`, `#1736`; 2026-11-16).
- **ProRes codec coverage and V4L2 node numbering:** `apple-prores` binds on `T6000`/`T6040`/`T6041`/`T6050`/`T8140` (not yet `T8112`/`T602x`/`T603x`, where `t8112-scdc` also lacks a driver); its `/dev/videoN` number moves with probe order, so always select by V4L2 card/driver name (`linux#1733`, hardware trace `20261116-stalehw`; 2026-11-16).
- **PIODMA nodes without `power-domains`:** unused `apple-piodma` tunnel nodes stay disabled unless given their block `power-domains`; probing an unpowered block/DART triggers an SError (hardware trace `20261116-stalehw`; 2026-11-16).
- **M3/M4 Air RTC wake device:** on `J615` (and `T8122`/`T8132` Airs), `s2idle` wakealarm lives on `/sys/class/rtc/rtc0` (`apple-pmu-rtc`), whereas `rtc1` (`macsmc-rtc`) has no `wakealarm` (hardware trace `20261122-j713-extmon-2783`; 2026-11-22).
- **Docked lid-close behaviour under `systemd-logind`:** with an external display attached (e.g., `J713` docked), `logind` ignores lid close by default (`HandleLidSwitchDocked=ignore`), so lid-wake tests must trigger suspend explicitly after `LidClosed` (hardware trace `20261122-j713-extmon-2783`; 2026-11-22).
- **`T6040` deep sleep DT coverage:** after `linux#2215` merged (`f5c98532`), `T6040` deep sleep is wired for `J616s` only (`J614s`/`J773s` nodes remain disabled and `T6041` lacks a driver match) (`linux#2215`; 2026-11-29).

## Firmware-specific DTs and SoC code paths

- **`T8112` boards have separate `-fw27` DTs:** `t8112-j413-fw27.dts`, `-j415-fw27`, `-j473-fw27` and `-j493-fw27` are for macOS 27.x stub firmware; the plain DT is the 13.5-stub tree (`linux` `arch/arm64/boot/dts/apple/`, J415/J493 trees from `linux#3096`; 2026-12-01).
- **Why the M2 laptops need `-fw27` trees:** MTP (the keyboard/trackpad coprocessor, present only on the M2 laptops among `T8112` boards) must be handed over running on 27.x stubs, together with the firmware-27 trackpad power method (`linux#3096`; 2026-11-29).
- **`T8122` Airs carry `-25g83` DT variants:** `t8122-j613-25g83.dts` and `t8122-j615-25g83.dts` are for the 26.6.x (25G83) stub, alongside the 27.2 trees (`linux` DT files; 2026-12-01).
- **`J615` MTP and trackpad power:** the MTP is handed over running with a two-stage trackpad power method (`linux#2576`); the trackpad power method was later left to the driver (`linux#3323`) (`linux#2576`, `linux#3323`; 2026-11-29).
- **The M2 family is four SoC code paths:** `T8112` (J413, J415, J493, J473), `T6020` (J414s, J416s, J474s), `T6021` (J414c, J416c, J475c) and `T6022` (J475d, J180d; two dies). A fix proven on `J473`/`J413` only carries to boards on the same SoC path (DT files; 2026-11-25).
- **`T602x` 27.2 ADT has empty display `clock-ids`:** `disp0`/`dispextN` carry an empty `clock-ids` on the macOS 27.2 ADT; the kernel and aura treat an empty table as zero provider clocks. Before that every M2 Pro/Max/Ultra DCP failed to probe on 27.2 (boot framebuffer only). No `T602x` hardware row yet (`aura#512`, `linux#3094`; 2026-11-25).
- **`T602x` names external DCPs `dcpext0..N`:** `T8112` uses a single `dcpext`, so code that walks only `dcp`/`dcpext` misses them; on `T6022`, `dcpext4` is `dcpext0` of die 1 (`aura#512`, `t6022-jxxxd.dtsi`; 2026-11-25).
- **`T6022` DP tunnels are not wired yet:** see the open `linux#2790` and `linux#2457` before starting new work there (`linux#2790`, `linux#2457`; 2026-11-25).
- **Check sibling drift before adding a per-board DT property:** `scripts/dtc/apple-sibling-drift.py` warns when a change gives one board of a SoC a property its siblings lack (`linux#3097`; 2026-11-24).
- **CLPC nodes for platform profiles:** `T8112` got standalone CLPC platform profiles in `linux#3083`, `T602x` its CLPC DT node in `linux#3095` (`linux#3083`, `linux#3095`; 2026-11-29).
