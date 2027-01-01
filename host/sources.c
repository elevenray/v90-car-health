/* SPDX-License-Identifier: MIT
 * After host/sources.c and host/mark.c of sensus-glance, Copyright (c) 2026 hex, MIT: THIRD-PARTY.md. What it reads of the position, the speed, the VIN and
 * the network is not here, and must not come here.
 *
 * The unit's DLLs are its own business: a function may be missing, may write another size than it did in the one unit where this was read, or may end
 * the app. So the first call of each source in a run, and the loading of its DLL, stand under a mark on the disk, data\asking-<name>, that goes when
 * the call has come back. A run that finds such a mark of its own version at its start leaves that source out. Without a mark on the disk nothing is asked. */
#include "sources.h"
#include "decode.h"
#include "log.h"
#include "tile.h"

enum { ROOM = 1024, RAW_MOST = 48, SLOW_MS = 100, VERSION_MOST = 32 };

typedef struct { const wchar_t *name; void *at; } Function;
typedef struct Source {
  const wchar_t *name, *dll;
  Function *needs;
  DWORD every;                                           /* ms from one question to the next */
  int known;                                             /* the bytes of its block */
  int (*ask)(struct Source *, int first);                /* fills raw; how many bytes there were, or -1 */
  SourceState state;
  const wchar_t *note;                                   /* instead of the usual words for its state */
  int mark_stays;                                        /* the disk has not deleted it yet */
  DWORD asked;
  int due, bytes;
  BYTE raw[RAW_MOST];
} Source;

static BYTE room[ROOM] __attribute__((aligned(8)));      /* the unit writes in here only */

/* ---- the marks ---- */

static void mark_path(const Source *s, wchar_t to[320]) { wsprintfW(to, L"%sdata\\asking-%s", tile_base(), s->name); }

static DWORD version_bytes(char to[VERSION_MOST])
{
  const wchar_t *v = tile_version();
  DWORD n = 0;
  for (; v[n] && n < VERSION_MOST; n++) to[n] = (char)v[n];
  return n;
}

static int mark_there(const Source *s)                   /* of this version: a new one tries again */
{
  wchar_t path[320];
  char mine[VERSION_MOST], there[VERSION_MOST + 1];
  DWORD n = version_bytes(mine), got = 0;
  mark_path(s, path);
  HANDLE f = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
  if (f == INVALID_HANDLE_VALUE) return 0;
  if (!ReadFile(f, there, sizeof there, &got, 0)) got = 0;
  CloseHandle(f);
  return got == n && !memcmp(mine, there, n);
}

static int mark_put(const Source *s)                     /* 0: the disk does not take it, and nothing may be asked */
{
  wchar_t path[320];
  char mine[VERSION_MOST];
  DWORD n = version_bytes(mine), put = 0;
  mark_path(s, path);
  HANDLE f = CreateFileW(path, GENERIC_WRITE, 0, 0, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL | 0x80000000 /* FILE_FLAG_WRITE_THROUGH */, 0);
  if (f == INVALID_HANDLE_VALUE) return 0;
  int ok = WriteFile(f, mine, n, &put, 0) && put == n;
  ok = FlushFileBuffers(f) && ok;                        /* the unit itself may be gone in a moment */
  CloseHandle(f);
  if (!ok) DeleteFileW(path);
  return ok;
}

static void mark_drop(Source *s)
{
  wchar_t path[320];
  mark_path(s, path);
  s->mark_stays = !DeleteFileW(path);
}

/* ---- doors and range: QVICIFCarSignal of QtVictoriaIF.dll ---- */

typedef void (*Getter)(void *self, void *out);           /* a method that returns a struct */

/* How many bytes the getter writes. Two different fillings: a byte that is written, but equals the one, differs from the other */
static int measure(Getter get, void *car)
{
  static BYTE other[ROOM] __attribute__((aligned(8)));
  int n = ROOM;
  memset(room, 0x5a, ROOM);
  memset(other, 0xa5, ROOM);
  get(car, room);
  get(car, other);
  while (n && room[n - 1] == 0x5a && other[n - 1] == 0xa5) n--;
  return n;
}

static int ask_signals(Source *s, int first)
{
  static void *car;                                      /* one object for both getters */
  int n = s->bytes;
  Getter get = (Getter)s->needs[2].at;
  if (!car) {
    void *made = ((void *(*)(void))s->needs[0].at)();
    if (!made) return -1;
    ((void (*)(void *))s->needs[1].at)(made);
    car = made;
  }
  if (first) n = measure(get, car);
  else { memset(room, 0, ROOM); get(car, room); }
  memcpy(s->raw, room, n < RAW_MOST ? n : RAW_MOST);
  return n;
}

#define SIGNALS(getter) { { L"?GetInstance@QVICIFCarSignal@@SAPAV1@XZ", 0 }, { L"?Initialize@QVICIFCarSignal@@QAAXXZ", 0 }, { getter, 0 }, { 0, 0 } }
static Function doors_needs[] = SIGNALS(L"?GetInfoExtension@QVICIFCarSignal@@QBA?AUQVICIF_CarSignal_Info_Extension@@XZ");
static Function range_needs[] = SIGNALS(L"?GetInfo@QVICIFCarSignal@@QBA?AUQVICIF_CarSignal_Info@@XZ");

/* ---- tires and fuel use: APS_UserDataSetting of AppSettingLib.dll. An object for each question: whether an older one would follow the car is not known ---- */

static int ask_tires(Source *s, int first)
{
  (void)first;
  const Function *f = s->needs;
  ((void *(*)(void *))f[0].at)(room);
  for (int i = 0; i < TIRES; i++) s->raw[i] = (BYTE)((int (*)(void *, int))f[2].at)(room, i);      /* only the low byte counts */
  ((void (*)(void *))f[1].at)(room);
  return TIRES_BYTES;
}

static int ask_fuel(Source *s, int first)
{
  (void)first;
  const Function *f = s->needs;
  int fuel[2];
  ((void *(*)(void *))f[0].at)(room);
  fuel[0] = ((int (*)(void *))f[2].at)(room);
  fuel[1] = ((int (*)(void *))f[3].at)(room);
  ((void (*)(void *))f[1].at)(room);
  memcpy(s->raw, fuel, sizeof fuel);
  return FUEL_BYTES;
}

#define SETTINGS { L"??0APS_UserDataSetting@@QAA@XZ", 0 }, { L"??1APS_UserDataSetting@@UAA@XZ", 0 }
static Function tires_needs[] = { SETTINGS, { L"?GetTirePressure@APS_UserDataSetting@@QAAEE@Z", 0 }, { 0, 0 } };
static Function fuel_needs[] = { SETTINGS, { L"?GetCurrentFuelConsumption@APS_UserDataSetting@@QAAHXZ", 0 }, { L"?GetAvgFuelConsumption@APS_UserDataSetting@@QAAHXZ", 0 }, { 0, 0 } };

static Source source[SOURCES] = {
  [TIRES_SOURCE] = { .name = L"tires", .dll = L"AppSettingLib.dll", .needs = tires_needs, .every = 5000, .known = TIRES_BYTES, .ask = ask_tires },
  [DOORS_SOURCE] = { .name = L"doors", .dll = L"QtVictoriaIF.dll", .needs = doors_needs, .every = 1000, .known = DOORS_BYTES, .ask = ask_signals },
  [RANGE_SOURCE] = { .name = L"range", .dll = L"QtVictoriaIF.dll", .needs = range_needs, .every = 5000, .known = RANGE_BYTES, .ask = ask_signals },
  [FUEL_SOURCE] = { .name = L"fuel", .dll = L"AppSettingLib.dll", .needs = fuel_needs, .every = 10000, .known = FUEL_BYTES, .ask = ask_fuel },
};

/* ---- asking ---- */

static int found(Source *s)                              /* all that it needs is there */
{
  HANDLE dll = LoadLibraryW(s->dll);
  if (!dll) { ihu_log(L"[%s] %s: error %u", s->name, s->dll, GetLastError()); return 0; }
  for (Function *f = s->needs; f->name; f++)
    if (!(f->at = GetProcAddressW(dll, f->name))) { ihu_log(L"[%s] %s lacks %s", s->name, s->dll, f->name); return 0; }
  return 1;
}

static int ask(Source *s, int first)
{
  DWORD began = GetTickCount();
  int n = s->ask(s, first);
  DWORD took = GetTickCount() - began;
  if (took > SLOW_MS) ihu_log(L"[%s] asking took %u ms", s->name, took);
  return n;
}

/* Every call of a source in a run comes after this one has gone well */
static SourceState first_time(Source *s)
{
  if (!unit_car_calls()) { s->note = L"Left out: this is no IHU 3.2"; return ABSENT; }
  if (!mark_put(s)) { s->note = L"Left out: the disk takes no mark"; return ABSENT; }
  int n = found(s) ? ask(s, 1) : -1;
  mark_drop(s);
  if (n < 0) return ABSENT;
  s->bytes = n;
  return n == s->known ? WORKS : ODD;
}

/* The log is for the state alone, and for the raw bytes of tires and doors at the first answer: other apps can read it. Range and fuel use stay on the page */
static void log_state(SourceId id)
{
  wchar_t says[SAYS_TEXT], raw[RAW_TEXT];
  const Source *s = source + id;
  source_says(id, says);
  source_raw(id, raw);
  int tell = s->state == WORKS && (id == TIRES_SOURCE || id == DOORS_SOURCE);
  ihu_log(L"[%s] %s%s%s", s->name, says, tell ? L": " : L"", tell ? raw : L"");
}

static int turn(Source *s)
{
  SourceState was = s->state;
  BYTE before[RAW_MOST];
  memcpy(before, s->raw, sizeof before);
  s->asked = GetTickCount();
  s->due = 0;
  if (s->mark_stays) mark_drop(s);
  if (s->state == UNTRIED) s->state = first_time(s);
  else if (ask(s, 0) < 0) s->state = ABSENT;
  if (s->state != was) log_state(s - source);
  return s->state != was || memcmp(before, s->raw, sizeof before);
}

void sources_begin(void)
{
  for (Source *s = source; s < source + SOURCES; s++) {
    s->due = 1;
    if (!mark_there(s)) continue;
    s->state = SKIPPED;
    log_state(s - source);
  }
}

int sources_beat(void)
{
  DWORD now = GetTickCount();
  for (Source *s = source; s < source + SOURCES; s++) {
    if (s->state == ABSENT || s->state == SKIPPED || (!s->due && now - s->asked < s->every)) continue;
    return turn(s);                                      /* the others at the next beats: a slow call holds the page */
  }
  return 0;
}

void sources_soon(void) { for (Source *s = source; s < source + SOURCES; s++) s->due = 1; }

int sources_ask(SourceId id)
{
  if (source[id].state == WORKS) turn(source + id);
  return source[id].state == WORKS;
}

/* ---- telling ---- */

const BYTE *source_block(SourceId id) { return source[id].state == WORKS ? source[id].raw : 0; }

void source_says(SourceId id, wchar_t to[SAYS_TEXT])
{
  const Source *s = source + id;
  if (s->note) { wsprintfW(to, L"%s", s->note); return; }
  switch (s->state) {
    case UNTRIED: wsprintfW(to, L"Waiting"); break;
    case WORKS: wsprintfW(to, L"Works"); break;
    case ABSENT: wsprintfW(to, L"This unit does not give it"); break;
    case SKIPPED: wsprintfW(to, L"Left out: the app ended while asking it"); break;
    case ODD: wsprintfW(to, L"Left out: %d bytes, expected %d", s->bytes, s->known); break;
  }
}

void source_raw(SourceId id, wchar_t to[RAW_TEXT])
{
  const Source *s = source + id;
  int n = 0, count = s->bytes < RAW_MOST ? s->bytes : RAW_MOST;
  to[0] = 0;
  if (s->state != WORKS && s->state != ODD) return;
  for (int i = 0; i < count; i++) n += s->state == ODD || id == RANGE_SOURCE || id == FUEL_SOURCE ? wsprintfW(to + n, L"%s%02x", i ? L" " : L"", s->raw[i]) : wsprintfW(to + n, L"%s%d", i ? L" " : L"", s->raw[i]);
}
