# Shipping Workflow

> **Status: PROPOSED.** End-to-end qualification workflow for cutting and validating a shippable Aurora release across M1–M6 and Neo hardware. Pairs with [`branching-and-releases.md`](branching-and-releases.md), [`tracing-guidelines.md`](tracing-guidelines.md) and [`aurora-diag/docs/SHIPPING.md`](https://github.com/aurora-silicon/aurora-diag/blob/main/docs/SHIPPING.md).

Kind: defaults, except lines marked **Hard rule**.

## 1. Stage 1 and firmware once, automate the rest

1. **Provision Stage 1 and firmware once per test Mac.** Use `aurora-installer` to create the Stage 1 container and collect the required firmware payload for that machine. Keep the verified macOS Recovery path and a known-good fallback boot intact ([`tracing-guidelines.md`](tracing-guidelines.md)).
2. **Automate clean installs over USB.** On Mac-to-Mac lab rigs connected over USB, enable `aura-proxy` mode by default on the test stub so the controller can load Linux over the cable, run a clean installation onto internal NVMe, and verify the real boot path by chainloading `aura` that loads Stage 2 from NVMe. This exercises the full NVMe Stage 2 → U-Boot → bootloader → Linux path so the same install boots standalone once the `aura-proxy` boot argument is removed.

## 2. First-boot and hardware qualification

Keep displays, docks and peripherals attached throughout automated bring-up validation so every path stays under continuous test. Every automated check runs on the **default kernel command line** and shipped packages ([`pre-pr-checklist.md`](../pre-pr-checklist.md)).

### Autonomous gate (`aurora-diag`)

Run the qualification gates defined in [`aurora-diag/docs/SHIPPING.md`](https://github.com/aurora-silicon/aurora-diag/blob/main/docs/SHIPPING.md):

1. **First-boot platform and combined shipping gate:**
   - `sudo aurora-diag gate shipping --json` (platform, GPU scaling, V4L2/VA-API video, power, display) with `--require-output` matching the physically attached panels/docks and `--require-clpc` where CLPC is present.
   - `sudo aurora-diag gate platform --json` as the read-only baseline snapshot before each power or USB transition.
   - Exit `0` means every requested check passed; exit `1` requires reviewing every warning or skip explicitly; exit `2` blocks release.
2. **Early display bring-up:**
   - Verify early DCP bind (`display.bind`) and active independent CRTC pipes for the internal panel, native HDMI and USB-C/docked displays (especially on headless desktops such as Mac mini / Mac Studio where display output is always external).
3. **Built-in input handoff (U-Boot → Linux):**
   - Confirm built-in keyboard and trackpad work in U-Boot **and** cleanly hand off / reset into Linux (`mtp.keyboard`, `mtp.trackpad` or `spi.*`) with no reset workaround. Linux event nodes prove enumeration only; pair with real input verification.
4. **GPU, PMP/CLPC, thermals and scaling:**
   - Confirm `pmp` and `clpc` bind, hwmon thermal channels are within bounds, fan telemetry is sane (where fans exist), and GPU OPP/pstate scales up under load and returns to idle (`gpu-scale`) with zero new kernel errors.
5. **Radios:**
   - Confirm Wi-Fi link and real transfer (`wifi.link`) and powered Bluetooth controller (`bluetooth.power`) with a paired device in use.
6. **Desktop workloads and power:**
   - Run `aurora-diag gate session` (`browser`, `steam`, `proton`) and `aurora-diag gate flatpak` as the desktop user without driver overrides, confirming hardware rendering and clean execution (including SME-without-SVE hosts).
   - Capture settled `gate power --scenario idle --seconds 60` and `--scenario browser --seconds 60`.
7. **USB software reconnects:**
   - Capture a fresh `platform` baseline, cycle only a disposable non-storage, non-control USB port, and run `aurora-diag gate shipping ... --after-usb before.json <port>` to verify re-enumeration (new USB address, same product, same port) and exercise the device.
8. **Deep sleep and `s2idle` matrix:**
   - Before every sleep cycle, arm the host controller's watchdog, remote reset route and wake source ([`tracing-guidelines.md`](tracing-guidelines.md)).
   - Run paired `before` / `after` rows with `--after-sleep before.json --sleep-mode <s2idle|deep>` across AC and battery, docked and undocked, and after active GPU/browser workloads. Inspect the full kernel log across the sleep window for faults, link timeouts or wake errors.

## 3. Record evidence on the validation board

- **Hard rule.** Record redacted JSON outputs, exact exit codes, booted kernel commit SHA, `aura` / U-Boot versions, Mesa commit and stub version. Never include host names, usernames, serial numbers, MAC/IP addresses or credentials.
- Update the affected Mac's rows in [`aurora-silicon/hardware-validation`](https://github.com/aurora-silicon/hardware-validation) using `tools/hv set` with links to the redacted evidence logs and any tracking issues for `partial` or `broken` items.

## 4. Manual sign-off before shipping

Request human validation only after the automated gates pass and any remaining skips or gaps are explicitly listed:

- Visual check of first boot, early display output, mode stability and external HDMI / USB-C dock hotplug.
- Interactive keyboard and trackpad check in both U-Boot and the Linux session.
- Audio playback/capture, camera, Touch ID (internal and external where available) and Bluetooth peripheral check.
- Sustained thermal/CLPC load and real-world desktop/game responsiveness check.
