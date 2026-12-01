# Hack Assembler in Python

A complete, two-pass Hack assembler built in Python as a Nand to Tetris capstone project.
It converts Hack assembly language (`.asm`) programs into 16-bit binary machine code (`.hack`)
files that run on the Hack computer described in the Nand to Tetris course.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Problem Statement](#problem-statement)
3. [Objectives](#objectives)
4. [How Hack Assembly Works](#how-hack-assembly-works)
5. [A-Instruction Format](#a-instruction-format)
6. [C-Instruction Format](#c-instruction-format)
7. [Label Handling](#label-handling)
8. [Symbol Table](#symbol-table)
9. [First Pass and Second Pass](#first-pass-and-second-pass)
10. [Extra Feature — K mod 3](#extra-feature--k-mod-3)
11. [Folder Structure](#folder-structure)
12. [Installation and Setup](#installation-and-setup)
13. [How to Run](#how-to-run)
14. [How to Test](#how-to-test)
15. [Example Input and Output](#example-input-and-output)
16. [Limitations](#limitations)
17. [Future Improvements](#future-improvements)

---

## Project Overview

An assembler is a program that translates human-readable assembly language into binary machine code.
This project implements the full assembler for the Hack computer — a simple 16-bit educational computer
designed by Noam Nisan and Shimon Schocken for their Nand to Tetris course (nand2tetris.org).

The assembler reads a `.asm` source file, strips comments and whitespace, resolves symbols and labels
through a two-pass algorithm, and writes a `.hack` output file containing one 16-bit binary instruction
per line.

---

## Problem Statement

Assembly language programs contain:

- **Symbolic labels** like `(LOOP)` or `(END)` — these are not real instructions; they just mark positions.
- **Symbolic variables** like `@counter` — these need to be assigned RAM addresses.
- **Predefined symbols** like `@SCREEN`, `@KBD`, `@R0` — standard Hack memory-mapped addresses.
- **Numeric literals** like `@2` or `@16384`.
- **Comments** (`//`) and blank lines that must be ignored.

A single-pass approach cannot resolve a forward reference (a label used before it is declared).
The two-pass solution handles this cleanly.

---

## Objectives

- Implement a complete, correct Hack assembler in pure Python 3.
- Handle A-instructions, C-instructions, labels, and all symbol types.
- Produce bit-perfect output matching the official Nand to Tetris expected results.
- Implement the extra feature assigned by `K mod 3`.
- Provide automated tests covering every component.
- Keep the code beginner-friendly and easy to explain.

---

## How Hack Assembly Works

A Hack assembly program is a plain text file. Each meaningful line is one of three things:

| Type | Example | Description |
|------|---------|-------------|
| A-instruction | `@42` or `@LOOP` | Load a value or address into the A register |
| C-instruction | `D=A`, `M=D`, `D;JGT` | Computation + optional destination + optional jump |
| Label (pseudo) | `(LOOP)` | Marks a ROM address; not an instruction itself |

Blank lines and anything after `//` are ignored.

---

## A-Instruction Format

```
0 v v v v v v v v v v v v v v v
```

- Bit 15 is always `0`.
- Bits 14–0 are the 15-bit binary representation of the value.

**Numeric:** `@2` → `0000000000000010`

**Symbolic:** `@LOOP` → look up `LOOP` in the symbol table, then convert the address to 15-bit binary.

---

## C-Instruction Format

```
1 1 1 a c c c c c c d d d j j j
```

| Field | Bits | Meaning |
|-------|------|---------|
| `111` | 15–13 | C-instruction marker |
| `a` + `cccccc` | 12–6 | comp: what to compute |
| `ddd` | 5–3 | dest: where to store the result |
| `jjj` | 2–0 | jump: when to jump |

Examples:

| Assembly | Binary |
|----------|--------|
| `D=A` | `1110110000010000` |
| `M=D` | `1110001100001000` |
| `D;JGT` | `1110001100000001` |
| `0;JMP` | `1110101010000111` |

---

## Label Handling

A label like `(LOOP)` is a **pseudo-instruction** — it does not generate any binary output.
It simply marks the ROM address of the **next real instruction** that follows it.

The label name and its ROM address are stored in the symbol table during the **first pass**
so that any `@LOOP` reference encountered later in the second pass can be resolved correctly.

---

## Symbol Table

The symbol table is a dictionary mapping symbol names to integer addresses.

**Predefined symbols (always present):**

| Symbol | Address |
|--------|---------|
| SP | 0 |
| LCL | 1 |
| ARG | 2 |
| THIS | 3 |
| THAT | 4 |
| R0–R15 | 0–15 |
| SCREEN | 16384 |
| KBD | 24576 |

**Labels** are added during the first pass with their ROM address.

**Variables** (new symbols in A-instructions that are not numeric and not already in the table)
are allocated sequentially starting at RAM address 16.

---

## First Pass and Second Pass

### First Pass

Goal: build the symbol table for labels.

1. Read every line of the `.asm` file.
2. Remove comments (`//`) and strip whitespace.
3. Skip blank lines.
4. If the line is a label `(NAME)`:
   - Record `NAME → current_ROM_address` in the symbol table.
   - Do **not** increment the ROM counter — labels take no space.
5. If the line is an A-instruction or C-instruction:
   - Increment the ROM counter.
   - Save the line for the second pass.

After the first pass the symbol table contains all predefined symbols **and** all labels.

### Second Pass

Goal: translate every real instruction to 16-bit binary.

1. Walk through the saved instructions.
2. For each **A-instruction** (`@value`):
   - If `value` is a number → convert to 15-bit binary, prepend `0`.
   - If `value` is already in the symbol table → use its address.
   - Otherwise → allocate the next variable address (starting at 16), store it, use it.
3. For each **C-instruction** (`dest=comp;jump`):
   - Look up `comp`, `dest`, and `jump` in the translation tables.
   - Assemble the 16-bit string: `111` + comp_bits + dest_bits + jump_bits.
4. Write each 16-bit string on its own line in the `.hack` output file.

---

## Extra Feature — K mod 3

The student's K value is set in `config.py`. The assembler automatically activates the
correct feature based on `K mod 3`.

### Feature 0 — Symbol Export (`K mod 3 = 0`)

After every successful assembly, the complete symbol table (predefined symbols, labels,
and user variables) is written to `symbols.txt` in a human-readable two-column format.
This is useful for debugging symbol resolution.

### Feature 1 — Error Handling (`K mod 3 = 1`)

Invalid instructions (unrecognised comp/dest/jump fields, bad symbol names, out-of-range
values) are caught and reported with their source line number:

```
Line 7: Invalid comp field 'GARBAGE' in instruction 'D=GARBAGE'
```

The assembler continues processing the rest of the file and skips only the invalid line.

### Feature 2 — Duplicate Label Warning (`K mod 3 = 2`)

If the same label is declared more than once, a warning is printed:

```
Warning: Line 10: Duplicate label LOOP
```

The first declaration is kept; the duplicate is ignored. This prevents silent bugs caused
by accidentally reusing a label name.

---

## Folder Structure

```
Hack-Assembler-Python/
│
├── main.py          ← CLI entry point
├── assembler.py     ← Two-pass assembly engine
├── parser.py        ← Source file reading and instruction parsing
├── code.py          ← Binary translation tables (comp/dest/jump)
├── symbols.py       ← Symbol table class
├── config.py        ← K value and feature configuration
├── symbols.txt      ← Generated symbol export (Feature 0)
├── README.md
├── requirements.txt
│
├── test_files/
│   ├── Add.asm      ← Computes 2 + 3, stores in R0
│   ├── Max.asm      ← Computes max(R0, R1), stores in R2
│   ├── Rect.asm     ← Draws a filled rectangle on screen
│   └── Pong.asm     ← Paddle-movement demo
│
├── output/          ← Generated .hack files are written here
│
└── tests/
    └── test_assembler.py   ← 92 automated unit and integration tests
```

---

## Installation and Setup

Requirements: **Python 3.10 or later** (uses the `X | Y` type-union syntax).
No third-party packages are needed.

```bash
# 1. Clone or download the project
# 2. Open a terminal in the project folder
cd Hack-Assembler-Python
```

That is all. No `pip install` required.

---

## How to Run

**Assemble a specific file:**

```bash
python main.py test_files/Add.asm
python main.py test_files/Max.asm
python main.py test_files/Rect.asm
python main.py test_files/Pong.asm
```

**Interactive menu (no argument):**

```bash
python main.py
```

A numbered menu appears listing the four sample programs.

**Output** is written to the `output/` folder as `<name>.hack`.

---

## How to Test

```bash
python -m unittest tests/test_assembler.py -v
```

This runs 92 tests covering:

- Strip-line and comment removal
- Instruction type detection
- A-instruction, C-instruction, and label parsing
- Binary conversion (all comp/dest/jump codes)
- Symbol table (predefined symbols, label storage, variable allocation)
- First-pass label address calculation
- Second-pass binary translation
- Error detection for invalid instructions
- Duplicate-label handling
- Bit-width validation (every output line is exactly 16 characters)
- Known-good Add.asm output comparison
- Full-file assembly of all four sample programs
- K mod 3 feature selection

---

## Example Input and Output

**Input (`test_files/Add.asm`):**

```asm
// Computes R0 = 2 + 3
@2
D=A
@3
D=D+A
@0
M=D
```

**Output (`output/Add.hack`):**

```
0000000000000010
1110110000010000
0000000000000011
1110000010010000
0000000000000000
1110001100001000
```

**Line-by-line explanation:**

| Assembly | Binary | Explanation |
|----------|--------|-------------|
| `@2` | `0000000000000010` | A-instruction: load 2 into A |
| `D=A` | `1110110000010000` | C-instruction: D ← A |
| `@3` | `0000000000000011` | A-instruction: load 3 into A |
| `D=D+A` | `1110000010010000` | C-instruction: D ← D + A |
| `@0` | `0000000000000000` | A-instruction: load 0 into A |
| `M=D` | `1110001100001000` | C-instruction: RAM[A] ← D |

---

## Limitations

- Handles only the standard Hack instruction set (no macros or extensions).
- Does not validate that the program fits in the 32K ROM.
- The Pong.asm included here is a simplified educational demo, not the full nand2tetris Pong game.
- Python 3.10+ is required for the `X | Y` type-union syntax used in type hints.

---

## Future Improvements

- Support for assembler macros.
- Hex or decimal output modes alongside binary.
- A graphical interface for step-by-step assembly visualisation.
- Integration with the Hack CPU emulator for direct execution.
- Support for the full official Pong.asm (which is several thousand lines).
- A `--verbose` flag that prints each instruction alongside its binary translation.
