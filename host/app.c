/* SPDX-License-Identifier: MIT
 * The app's side of the program: the moments that the kit's tile.cpp calls (kit/host/tile.h), and what the page is told. It judges nothing: that is src/Health.js.
 * After host/app.c and host/keep.c of sensus-glance, Copyright (c) 2026 hex, MIT: THIRD-PARTY.md */
#include "decode.h"
#include "log.h"
#include "sources.h"
#include "tile.h"

/* ---- how the parts look when all is shut: data\shut has it ---- */

static BYTE shut[PARTS];
static int shut_known;

static void shut_path(wchar_t to[320]) { wsprintfW(to, L"%sdata\\shut", tile_base()); }

static void shut_load(void)
{
  wchar_t path[320];
  BYTE there[PARTS + 1];
  DWORD got = 0;
  shut_path(path);
  HANDLE f = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
  if (f == INVALID_HANDLE_VALUE) return;
  if (!ReadFile(f, there, sizeof there, &got, 0)) got = 0;
  CloseHandle(f);
  if (got != PARTS || !shut_usable(there)) { ihu_log(L"[shut] data\\shut is of no use: left out"); return; }
  memcpy(shut, there, PARTS);
  shut_known = 1;
}

static int shut_save(const BYTE *block)
{
  wchar_t path[320];
  DWORD put = 0;
  shut_path(path);
  HANDLE f = CreateFileW(path, GENERIC_WRITE, 0, 0, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, 0);
  if (f == INVALID_HANDLE_VALUE) return 0;
  int ok = WriteFile(f, block, PARTS, &put, 0) && put == PARTS;
  FlushFileBuffers(f);
  CloseHandle(f);
  if (!ok) { DeleteFileW(path); shut_known = 0; return 0; }
  memcpy(shut, block, PARTS);
  return shut_known = 1;
}

/* ---- the page ---- */

enum { PARTS_NONE, PARTS_NEED_SHUT, PARTS_KNOWN };       /* main.qml's partsState */

static void tell(const char *name, const wchar_t *text) { tile_set_text(name, text, (int)ihu_wcslen(text)); }

static void show(void)
{
  static const char *const SAYS[SOURCES] = { "tiresSays", "doorsSays", "rangeSays", "fuelSays" }, *const RAW[SOURCES] = { "tiresRaw", "doorsRaw", "rangeRaw", "fuelRaw" };
  static const char *const TIRE[TIRES] = { "tire1", "tire2", "tire3", "tire4" };
  const BYTE *tires = source_block(TIRES_SOURCE), *doors = source_block(DOORS_SOURCE), *range = source_block(RANGE_SOURCE), *fuel = source_block(FUEL_SOURCE);
  wchar_t says[SAYS_TEXT], raw[RAW_TEXT];
  Parts p = { 0, 0 };
  if (doors && shut_known) p = parts_now(doors, shut);
  for (int i = 0; i < TIRES; i++) tile_set(TIRE[i], tires ? tire_mbar(tires[i]) : UNKNOWN);
  tile_set("partsState", !doors ? PARTS_NONE : !shut_known ? PARTS_NEED_SHUT : PARTS_KNOWN);
  tile_set("partsSeen", p.seen);
  tile_set("partsOpen", p.open);
  tile_set("range", range ? range_amount(range) : UNKNOWN);
  tile_set("fuelLast", fuel ? fuel_tenths(fuel) : UNKNOWN);
  tile_set("fuelAverage", fuel ? fuel_tenths(fuel + 4) : UNKNOWN);
  for (int i = 0; i < SOURCES; i++) {
    source_says(i, says); tell(SAYS[i], says);
    source_raw(i, raw); tell(RAW[i], raw);
  }
}

void keep_shut(void)                                     /* the owner says that all is shut */
{
  const wchar_t *said;
  if (!sources_ask(DOORS_SOURCE) || !shut_usable(source_block(DOORS_SOURCE))) said = L"Not saved: the car does not give the doors";
  else if (!shut_save(source_block(DOORS_SOURCE))) said = L"Not saved: the disk does not take it";
  else said = L"Saved";
  ihu_log(L"[shut] %s", said);
  tell("shutSays", said);
  show();
}

/* ---- the moments ---- */

void on_start(void) { shut_load(); sources_begin(); show(); }
void on_beat(void) { if (tile_shown() && sources_beat()) show(); }       /* off the screen nothing is asked */
void on_shown(int shown) { if (shown) sources_soon(); }
