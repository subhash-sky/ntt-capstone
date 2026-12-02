// =============================================================================
// Computer.tst — Test Script for full Computer chip
// Tests the complete computer running Add.asm program
//
// Program loaded: Add.hack  (computes RAM[0] = 2 + 3)
// Expected final result: RAM[0] = 5
// =============================================================================

load Computer.hdl,
output-file Computer.out,
compare-to Computer.cmp,
output-list time%S1.4.1 reset%B2.1.1;

// ─────────────────────────────────────────────────────────────
// RESET — start program from beginning
// ─────────────────────────────────────────────────────────────
set reset 1,
tick, tock,
output;

set reset 0,
// Run 6 clock cycles (Add.asm has 6 instructions)
tick, tock, output;  // cycle 1: @2
tick, tock, output;  // cycle 2: D=A
tick, tock, output;  // cycle 3: @3
tick, tock, output;  // cycle 4: D=D+A
tick, tock, output;  // cycle 5: @0
tick, tock, output;  // cycle 6: M=D  → RAM[0] = 5
