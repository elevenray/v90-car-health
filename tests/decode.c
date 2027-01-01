/* host/decode.c on a computer: cc -I host tests/decode.c host/decode.c */
#include <stdio.h>
#include "decode.h"
static int bad;
#define IS(got, want) do { int g = (got), w = (want); if (g != w) { printf("line %d: %s is %d, not %d\n", __LINE__, #got, g, w); bad = 1; } } while (0)
static void put(unsigned char *to, int n) { for (int i = 0; i < 4; i++) to[i] = (unsigned)n >> 8 * i & 255; }
int main(void)
{
  IS(tire_mbar(0), UNKNOWN); IS(tire_mbar(1), 25); IS(tire_mbar(99), 2475); IS(tire_mbar(160), 4000); IS(tire_mbar(161), UNKNOWN); IS(tire_mbar(255), UNKNOWN);
  unsigned char block[RANGE_BYTES] = { 0 };
  IS(range_amount(block), UNKNOWN);
  put(block + 36, 750); IS(range_amount(block), 750);
  put(block + 12, 4); put(block + 16, 2); IS(range_amount(block), 750);
  put(block + 20, 2); IS(range_amount(block), UNKNOWN);
  put(block + 20, 0); put(block + 36, -5); IS(range_amount(block), UNKNOWN); put(block + 36, 3000); IS(range_amount(block), UNKNOWN);
  unsigned char f[4];
  put(f, 0); IS(fuel_tenths(f), UNKNOWN); put(f, 97); IS(fuel_tenths(f), 97); put(f, 999); IS(fuel_tenths(f), 999); put(f, 1000); IS(fuel_tenths(f), UNKNOWN); put(f, -1); IS(fuel_tenths(f), UNKNOWN);
  unsigned char shut[DOORS_BYTES] = { 1, 1, 1, 1, 1, 1, 1, 1, 1, 0 }, now[DOORS_BYTES] = { 1, 1, 1, 1, 1, 1, 1, 1, 1, 0 };
  IS(shut_usable(shut), 1);                              /* this car's roof says nothing, and it need not */
  IS(parts_now(now, shut).seen, 0x1ff); IS(parts_now(now, shut).open, 0);
  now[1] = 2; IS(parts_now(now, shut).open, 1 << 1);
  now[1] = 0; IS(parts_now(now, shut).open, 0); IS(parts_now(now, shut).seen, 0x1fd);     /* a 0 is no reading: not open, and not shut */
  now[9] = 2; IS(parts_now(now, shut).seen >> 9, 0);
  shut[4] = 0; IS(shut_usable(shut), 0);
  return bad;
}
