# Drive rules

How MiSTeward handles writing to a drive, and ejecting one. They hold for a USB drive and for a virtual one, on any board.

**Status, January 1, 2027:** MiSTeward only reads. Nothing below is built yet. Whoever adds writing follows these rules,
or changes them here first.

## Which drive

1. One drive is active: USB or virtual. It never changes by itself.
2. A change needs an eject first.
3. Every drive starts read-only. Writing is switched on per disk image.

## Writing

4. MiSTeward writes only inside files that already exist, and never changes their size. So it never touches the file
   table, folders or names. A failure can damage the sector being written, not the file system.
5. One write at a time, in the order the core asked. No write is kept back to be done later.
6. The core is told "done" only when the drive has confirmed. MiSTer's protocol allows this: in `hps_io`, `sd_ack` stays
   high until the sector command (0x18) ends, so the command is held open until then.
7. MiSTeward keeps a copy of the sector until the drive confirms. After an error it tries the same sector again, three
   times in all.
8. If it still fails, the drive becomes read-only and the failure is reported. It is never hidden.
9. About one second after the last write, the drive is told to save its own cache (SCSI 0x35). A drive that does not know
   this command is not an error.

The wires are there: usb_hid_host has `msc_tx_data`, `msc_tx_valid` and `msc_tx_ready`.

## Eject

10. In this order: take no new writes, finish the open one, have the drive save its cache (0x35), stop the drive (0x1B),
    tell the core that the disk is gone (image size 0), report "safe to remove".
11. MiSTeward does this. The core does not need to know about ejecting.
12. DOS can hold data of its own in a disk cache. Eject at the DOS prompt, not inside a program.
13. A drive pulled out without eject counts as gone. What was not confirmed is lost, and that is reported. When the drive
    comes back, it is read afresh before anything is written.

## Virtual drive

A virtual drive is a disk image in a file on another computer, reached over a network.

14. It answers the same SCSI commands as a USB drive, so MiSTeward sees no difference.
15. Each request has a number. A repeated request is answered again and never carried out twice.
16. A write is confirmed only once it is saved in the file.
17. If the network drops, the request waits and is repeated. This is not an eject.
18. The image is open in one place at a time. The computer that holds it locks the file.

## Before writing counts as finished

A simulation of each of these, with the file system checked by Linux's own tools afterwards:

- The drive refuses a write
- The confirmation of a write gets lost
- The drive is pulled out during a write
- An eject comes during a write
- The network drops during a write (virtual drive)
