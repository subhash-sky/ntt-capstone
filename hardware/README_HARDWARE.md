# Hardware Files — Nand to Tetris Project 5

Yeh teen HDL files Hack Computer ka complete hardware implementation hain.

## Files

| File | Chip | Kya karta hai |
|------|------|---------------|
| `CPU.hdl` | CPU | Instruction fetch, decode, execute |
| `Memory.hdl` | Memory | RAM + Screen + Keyboard memory map |
| `Computer.hdl` | Computer | CPU + Memory + ROM — complete computer |

## Chip IDE mein kaise test karein

### Online (Browser)
1. **https://nand2tetris.github.io/web-ide/chip**
2. "Load Chip" → `CPU.hdl` select karo
3. Inputs set karo, Eval / Tick-Tock dabao

### Desktop (Official Tool)
1. https://www.nand2tetris.org/software se download karo
2. `HardwareSimulator.bat` chalao
3. File → Load Chip → apni `.hdl` file

## CPU.hdl Internals

```
instruction[15] = 0  →  A-instruction  (load value into A register)
instruction[15] = 1  →  C-instruction  (compute + store + maybe jump)

C-instruction bit layout:
  15 14 13 12 11 10  9  8  7  6  5  4  3  2  1  0
   1  1  1  a c1 c2 c3 c4 c5 c6 d1 d2 d3 j1 j2 j3
             └─────── comp ──────┘ └─dest─┘ └jump┘

a=0: comp uses A register
a=1: comp uses M (Memory[A])

dest bits:  d1=A, d2=D, d3=M
jump bits:  j1=JLT, j2=JEQ, j3=JGT
```

## Memory.hdl Address Map

```
0     – 16383  →  RAM16K   (data memory)
16384 – 24575  →  Screen   (memory-mapped display, 8192 words)
24576          →  Keyboard  (read-only, current key code)

Decoding:
  address[14] = 0  →  RAM
  address[14] = 1  →  I/O
    address[13] = 0  →  Screen
    address[13] = 1  →  Keyboard
```

## Computer.hdl Connections

```
reset → CPU
ROM32K(address=PC)  → instruction → CPU
CPU  → (outM, writeM, addressM) → Memory
Memory(out=inM) → CPU
CPU  → pc → ROM32K
```
