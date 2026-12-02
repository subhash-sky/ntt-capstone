// =============================================================================
// CPU.tst — Test Script for CPU chip
// Load this in the Hardware Simulator to test the CPU.
// =============================================================================

load CPU.hdl,
output-file CPU.out,
compare-to CPU.cmp,
output-list time%S1.4.1 inM%D1.6.1 instruction%B0.16.1 reset%B2.1.1 outM%D1.6.1 writeM%B3.1.1 addressM%D1.6.1 pc%D0.5.1;

// ─────────────────────────────────────────────────────────────
// TEST 1: A-instruction  @2  (instruction = 0000000000000010)
// Expected: A register = 2, PC = 1, writeM = 0
// ─────────────────────────────────────────────────────────────
set instruction %B0000000000000010,  // @2
set inM 0,
set reset 0,
tick, tock,
output;
// Expected: addressM=2, pc=1, writeM=0

// ─────────────────────────────────────────────────────────────
// TEST 2: C-instruction  D=A  (instruction = 1110110000010000)
// A=2 from previous step. Expected: D=2, PC=2
// ─────────────────────────────────────────────────────────────
set instruction %B1110110000010000,  // D=A
tick, tock,
output;
// Expected: pc=2, writeM=0

// ─────────────────────────────────────────────────────────────
// TEST 3: A-instruction  @3  (instruction = 0000000000000011)
// Expected: A=3, PC=3
// ─────────────────────────────────────────────────────────────
set instruction %B0000000000000011,  // @3
tick, tock,
output;
// Expected: addressM=3, pc=3

// ─────────────────────────────────────────────────────────────
// TEST 4: C-instruction  D=D+A  (instruction = 1110000010010000)
// D=2, A=3. Expected: D=5, PC=4
// ─────────────────────────────────────────────────────────────
set instruction %B1110000010010000,  // D=D+A
tick, tock,
output;
// Expected: pc=4

// ─────────────────────────────────────────────────────────────
// TEST 5: A-instruction  @0  (instruction = 0000000000000000)
// Expected: A=0, PC=5
// ─────────────────────────────────────────────────────────────
set instruction %B0000000000000000,  // @0
tick, tock,
output;
// Expected: addressM=0, pc=5

// ─────────────────────────────────────────────────────────────
// TEST 6: C-instruction  M=D  (instruction = 1110001100001000)
// D=5, A=0. Expected: outM=5, writeM=1, addressM=0, PC=6
// ─────────────────────────────────────────────────────────────
set instruction %B1110001100001000,  // M=D
tick, tock,
output;
// Expected: outM=5, writeM=1, addressM=0, pc=6

// ─────────────────────────────────────────────────────────────
// TEST 7: Reset
// ─────────────────────────────────────────────────────────────
set reset 1,
tick, tock,
output;
// Expected: pc=0

set reset 0,
tick, tock,
output;
