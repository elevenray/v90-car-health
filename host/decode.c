/* SPDX-License-Identifier: MIT
 * After host/decode.c of sensus-glance, Copyright (c) 2026 hex, MIT: THIRD-PARTY.md */
#include "decode.h"

static int number(const unsigned char *b) { return (int)(b[0] | b[1] << 8 | b[2] << 16 | (unsigned)b[3] << 24); }

/* 0.025 bar each. 0 and 255 are no reading, and more than 4 bar is no tire's. A tire that is nearly flat is known: the page warns of it */
int tire_mbar(unsigned char raw) { return raw >= 1 && raw <= 160 ? raw * 25 : UNKNOWN; }

/* 4, 2 and 2 stand for unknown units: the car has not filled in the block yet. A 0 may be no reading as well */
int range_amount(const unsigned char *block)
{
  int amount = number(block + 36);
  if (number(block + 12) == 4 && number(block + 16) == 2 && number(block + 20) == 2) return UNKNOWN;
  return amount > 0 && amount < 3000 ? amount : UNKNOWN;
}

/* 0 is what a car that stands gives; 100 litres and more is no use of fuel */
int fuel_tenths(const unsigned char *four)
{
  int n = number(four);
  return n > 0 && n < 1000 ? n : UNKNOWN;
}

int shut_usable(const unsigned char *block)
{
  for (int i = 0; i < DOOR_PARTS; i++) if (!block[i]) return 0;
  return 1;
}

/* A 0 now, or a 0 when all was shut, tells nothing of that part: a car without a roof that opens may always give one */
Parts parts_now(const unsigned char *block, const unsigned char *shut)
{
  Parts p = { 0, 0 };
  for (int i = 0; i < PARTS; i++) {
    if (!block[i] || !shut[i]) continue;
    p.seen |= 1 << i;
    if (block[i] != shut[i]) p.open |= 1 << i;
  }
  return p;
}
