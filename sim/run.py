# This file is part of MiSTeward.
# SPDX-License-Identifier: GPL-3.0-or-later
"""Builds the service core and simulates it between a USB drive and MiSTer's hps_io: python3 sim/run.py

It lists the drive and loads games/TESTCORE/boot.rom into the core. FAT32 and exFAT, cores with 8 and 16 bits.
--short does FAT32 with 8 bits only."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import image
from misteward.gen import generate


def main():
    short = "--short" in sys.argv[1:]
    out = HERE.parent/"build"/"sim"
    out.mkdir(parents=True, exist_ok=True)
    print("Building the service core and its firmware", flush=True)
    size = generate(out, int(62.5e6))
    print(f"Firmware: {size} of 32768 bytes", flush=True)
    (out/"boot.rom").write_bytes(image.ROM)
    bad = []
    for wide in (0,) if short else (0, 1):
        print(f"Building the simulation, core with {16 if wide else 8} bits", flush=True)
        log = out/"build.log"
        with log.open("w") as f:
            built = subprocess.run(["verilator", "--binary", "--timing", "-O3", "-Wno-fatal", "-Wno-lint", "-Wno-style", "-Wno-PROCASSWIRE", "-Wno-BLKANDNBLK", "-j", "0",
                                    "--top-module", "tb", f"-GWIDE={wide}", "--Mdir", f"obj{wide}", "-CFLAGS", "-O2",
                                    *(str(p) for p in sorted(out.glob("*.v"))),
                                    *(str(HERE/name) for name in ("mister/hps_io.sv", "core_model.sv", "drive_model.v", "tb.sv"))],
                                   cwd=out, stdout=f, stderr=f)
        if built.returncode:
            raise SystemExit(f"The simulation does not build. See {log}")
        for name in ("FAT32",) if short else image.DRIVES:
            if not run(out, name, wide):
                bad.append(f"{name} with {16 if wide else 8} bits")
    if bad:
        raise SystemExit("\nMISTEWARD SIMULATION FAILED: " + ", ".join(bad))
    print("\nMISTEWARD SIMULATION OK: files listed, and boot.rom loaded into MiSTer's hps_io, every byte checked")


def run(out, name, wide):
    make, files, text = image.DRIVES[name]
    drive = out/f"{name}.img"
    make(drive)
    print(f"\n===== {name} drive, core with {16 if wide else 8} bits. This is what the service core prints:", flush=True)
    sim = subprocess.run([f"obj{wide}/Vtb", f"+image={drive}", f"+sectors={drive.stat().st_size//512}", f"+rom={out/'boot.rom'}"],
                         cwd=out, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    drive.unlink()
    seen = sim.stdout.replace(b"\r", b"")
    want = {f"File system: {name}": 3, "    <folder>  games": 3, f"{len(files) + 1} entries": 3,
            f"Loading games/TESTCORE/boot.rom, {len(image.ROM)} bytes": 2, f"[core: {len(image.ROM)} bytes, all right]": 2,
            "CORE READY": 2, "No MiSTer core": 1}
    want.update({f"{size:12}  {file}": 3 for file, size in files})
    missing = [w for w, times in want.items() if seen.count(b"\n" + w.encode() + b"\n") != times]
    if seen.count(b"core: TESTCORE;;F1,ROM,Load a file;O1,Aspect ratio,4:3,16:9;R0,Reset;V,v261230\n") != 2:
        missing.append("the menu text")
    if seen.count(b"says:\n" + text + b"LIST DONE\n") != 3:
        missing.append("the contents of misteward.txt")
    lines = seen.decode("ascii", "replace").splitlines()
    good = not missing and not sim.returncode
    if good:                                                            # One round is enough to read
        lines = lines[:lines.index("CORE READY") + 1]
    for i, line in enumerate(lines):
        if i < 2 or line != lines[i - 1] or line != lines[i - 2]:       # The same line over and over: twice is enough
            print(line)
    if missing:
        print("MISSING OR WRONG:", ", ".join(missing))
    return good


if __name__ == "__main__":
    main()
