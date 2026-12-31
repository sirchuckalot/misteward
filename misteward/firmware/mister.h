/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef MISTER_H
#define MISTER_H
#include <libfatfs/ff.h>
void mister_start(FATFS *fs, FIL *file);    /* Says which core is there and loads games/<core>/boot.rom into it */
#endif
