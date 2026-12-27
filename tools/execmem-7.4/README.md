# Review the executable window changes on Linux 7.4

This experiment asks how much of Aurora's executable memory support can
stand alone on upstream arm64. [extract.py](extract.py) reads two pinned
Git trees and writes five ordinary review diffs. It makes no commits,
updates no refs and produces no release artifacts. Keep these diffs out
of distribution builds. They show the current design, including existing
limitations that need discussion before submission.

## Reproduce

Use Python 3, Git with `--no-lazy-fetch`, and a Linux repository containing
both commits below. Run from this directory with `LINUX` pointing at the
repository root and `OUT` a fresh path outside it.

```sh
base=87b69755cfd30f028f8f8822a7f1ea88036f7d88
source=b8e678a10c6042dfe9d3024a67e09c6297deb815
python3 extract.py "$LINUX" "$OUT"
```

The extractor checks [SHA256SUMS](SHA256SUMS) before writing. Whole files
come from the source tree. For mixed files the recipe names the exact
source and destination lines. Treat the pins, selections and checksums
as one review unit. Reinspect each mixed file when changing either pin.

For an application check, set `TRIAL` to a clean disposable checkout of
`$base` and use an absolute `OUT`. The following commands change only that
checkout. The last command shows the remaining differences in selected files.

```sh
test "$(git -C "$TRIAL" rev-parse HEAD)" = "$base" &&
  test -z "$(git -C "$TRIAL" status --porcelain)" &&
  git -C "$TRIAL" apply --index "$OUT"/*.patch
git -C "$TRIAL" diff --cached --check
git -C "$TRIAL" diff --cached --name-only -z |
  xargs -0 git -C "$TRIAL" diff --cached "$source" --
```

## What to review

1. **MM** owns the pool, accounting, executable allocation and release,
   page allocator exclusions and the verification hook.
2. **Bindings** describe the bootloader's window.
3. **arm64** reserves the window, selects executable ranges, checks page
   tables and handles entry, faults, EFI, vDSO, kexec and hibernation.
   Review these together before enabling the feature.
4. **BPF** sizes the JIT limit from the pool.
5. **Documentation** describes the interface and boot contract. The pinned
   text on crash kernels is stale. It says the reservation is skipped and
   both types of kexec are refused. The extracted code retains the reservation
   and supports crash handoff to CPU 0 while refusing ordinary kexec.

The combined delta spans 26 files (+1972, -9). Thirteen match the Aurora
blobs exactly, including the generic allocator and architecture verifier.
The other thirteen have these boundaries.

- The parameters guide, arm64 index, both Kconfig files and both Makefiles
  take only the window entries. Distribution configs stay out.
- Entry assembly and SMP leave out the separate parking protocol and idle
  changes. Kexec retains the upstream stuck-CPU check. Hibernation takes
  the exit page logic without the platform layout and parking changes.
- Fault handling uses the 7.4 PFN lookup without Aurora's subpage field.
  Memory initialization omits tag storage and alternate page geometry.
  The zero page and its tag clearing cover one native page.
- The BPF file omits independent JIT error handling changes.

The boot CPU path still tests the CPU implementer and part number before
the window is known. Review whether the boot contract can supply a usable
capability that early. The draft also retains the downstream binding and
command line for inspection. The series does not establish hardware
equivalence or suitability for upstream.

## Test the combined series

Use [kunitconfig](kunitconfig) with the arm64 KUnit runner in a disposable
build environment. Run the same configuration once without the window
argument and once with it. On a build service pass the config through its
normal input mechanism. Check the boot log even when the runner exits zero.

```sh
./tools/testing/kunit/kunit.py run --arch arm64 --make_options LLVM=1 \
  --kunitconfig "$CONFIG" --qemu_args='-machine virtualization=on -smp 2' \
  --kernel_args='ctxr_exec_window=128M@0x40000000' --raw_output=all lazy_mmu_mode
```

The 16 KiB two-CPU QEMU run reached EL2, reserved the 128 MiB window and
reported 240 executable mappings with zero violations. The lazy MMU test
passed on both boots. The verifier checks mappings during boot. The KUnit
case is a smoke test. QEMU does not exercise Apple hardware enforcement,
the Apple boot CPU path, actual crash handoff or hibernation.

## Authorship

The generated files are comparisons of existing work. They have no new
author or sign-off. Consult the pinned source history when preparing
individual commits. Starting points include Diljit Singh's allocator
and arm64 support (`362a6d473652`, `5a4f741f6465`), Ryan Murray's crash
handoff (`98463e69f8f2`), Jonathan Goyvaerts's entry path (`8a515bbbcd47`),
fbalazsy's hibernation changes (`2ae0ad9e4e8c`) and Erik Bourget's verifier
walk (`fd1b1832e999`). Preserve the original commits and credits when
carrying code. Send any resulting fixes through normal review on main.
