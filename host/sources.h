/* SPDX-License-Identifier: MIT
 * Where the car's values come from: four sources, each asked by itself. All of it runs on Qt's thread, and all of it only reads. */
#pragma once
#include <ihu/ihu.h>
typedef enum { TIRES_SOURCE, DOORS_SOURCE, RANGE_SOURCE, FUEL_SOURCE, SOURCES } SourceId;
typedef enum {
  UNTRIED,
  WORKS,
  ABSENT,                                                /* not asked in this run: the unit has no such function, or the disk took no mark */
  SKIPPED,                                               /* a run before ended while this source was first asked */
  ODD                                                    /* its block has not the known size: the page shows the bytes, and no value is made of them */
} SourceState;
enum { SAYS_TEXT = 80, RAW_TEXT = 200 };

void sources_begin(void);                                /* once: leaves out those whose mark a run before has left */
int sources_beat(void);                                  /* asks one that is due. 1: a value or a state is another than before */
void sources_soon(void);                                 /* the page is back on the screen: all are due */
int sources_ask(SourceId id);                            /* now, if it works. 1: it has its known block */
const BYTE *source_block(SourceId id);                   /* the bytes of its known block, or 0 */
void source_says(SourceId id, wchar_t to[SAYS_TEXT]);    /* its state in plain words */
void source_raw(SourceId id, wchar_t to[RAW_TEXT]);      /* its raw numbers, for the page */
