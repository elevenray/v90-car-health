/* SPDX-License-Identifier: MIT
 * What the car's raw bytes mean, as far as anybody knows. Raw blocks in, values out; UNKNOWN for all that is not known. No Windows in here:
 * tests/decode.c runs this file on a computer.
 * After host/decode.c of sensus-glance, Copyright (c) 2026 hex, MIT: THIRD-PARTY.md. */
#pragma once
enum { UNKNOWN = -1 };
enum { TIRES = 4, PARTS = 10, DOOR_PARTS = 5 };          /* parts: four doors, the tailgate, four windows, the roof. DOOR_PARTS: the first five */
enum { TIRES_BYTES = 4, DOORS_BYTES = 14, RANGE_BYTES = 40, FUEL_BYTES = 8 };

typedef struct { int seen, open; } Parts;                /* one bit for each part: the car has said how it is; it is open */

int tire_mbar(unsigned char raw);
int range_amount(const unsigned char *block);            /* the car does not say in which unit */
int fuel_tenths(const unsigned char *four);              /* of a litre for 100 km */
/* Nobody has written down which number means shut. So the owner says once when all is shut, and `shut` is what the car gave then */
int shut_usable(const unsigned char *block);             /* the doors and the tailgate all gave something */
Parts parts_now(const unsigned char *block, const unsigned char *shut);
