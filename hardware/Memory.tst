// =============================================================================
// Memory.tst — Test Script for Memory chip
// =============================================================================

load Memory.hdl,
output-file Memory.out,
compare-to Memory.cmp,
output-list time%S1.4.1 in%D1.6.1 load%B2.1.1 address%D2.6.1 out%D1.6.1;

// ─────────────────────────────────────────────────────────────
// TEST 1: Write to RAM (address 0)
// ─────────────────────────────────────────────────────────────
set in 50,
set load 1,
set address 0,
tick, tock,
output;
// Expected: out=50

// ─────────────────────────────────────────────────────────────
// TEST 2: Read back from RAM (address 0)
// ─────────────────────────────────────────────────────────────
set load 0,
set address 0,
eval,
output;
// Expected: out=50

// ─────────────────────────────────────────────────────────────
// TEST 3: Write to RAM (address 100)
// ─────────────────────────────────────────────────────────────
set in 999,
set load 1,
set address 100,
tick, tock,
output;
// Expected: out=999

// ─────────────────────────────────────────────────────────────
// TEST 4: Verify address 0 unchanged
// ─────────────────────────────────────────────────────────────
set load 0,
set address 0,
eval,
output;
// Expected: out=50

// ─────────────────────────────────────────────────────────────
// TEST 5: Write to Screen memory (address 16384 = SCREEN base)
// ─────────────────────────────────────────────────────────────
set in -1,
set load 1,
set address 16384,
tick, tock,
output;
// Expected: out=-1 (all 16 pixels black in first screen word)

// ─────────────────────────────────────────────────────────────
// TEST 6: Read Keyboard (address 24576)
// In simulation, keyboard = 0 when no key pressed
// ─────────────────────────────────────────────────────────────
set load 0,
set address 24576,
eval,
output;
// Expected: out=0 (no key pressed)
