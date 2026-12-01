# =============================================================================
# assembler.py — Two-Pass Hack Assembler Core
# =============================================================================
# Implements:
#   First Pass  — build the symbol table (labels only, no binary output)
#   Second Pass — translate every instruction to 16-bit binary
#
# Also implements all three extra features:
#   Feature 0 (K mod 3 = 0): export symbol table to symbols.txt
#   Feature 1 (K mod 3 = 1): graceful error handling with line numbers
#   Feature 2 (K mod 3 = 2): duplicate-label warnings with line numbers
# =============================================================================

import os

from config import ACTIVE_FEATURE, OUTPUT_DIR, SYMBOLS_FILE
from symbols import SymbolTable
from parser import (
    load_clean_lines,
    instruction_type,
    parse_a_instruction,
    parse_label,
    parse_c_instruction,
    A_INSTRUCTION,
    C_INSTRUCTION,
    LABEL,
)
from code import (
    translate_dest,
    translate_comp,
    translate_jump,
    value_to_binary,
)


# ---------------------------------------------------------------------------
# First Pass — collect labels into the symbol table
# ---------------------------------------------------------------------------

def first_pass(clean_lines: list[tuple[int, str]], symbol_table: SymbolTable) -> list[tuple[int, str, str]]:
    """
    Walk through all cleaned lines and register every label (pseudo-instruction)
    in the symbol table.

    Returns the same list filtered to only real instructions (A and C), each
    tagged with their instruction type for the second pass.

    Parameters
    ----------
    clean_lines : list of (original_line_number, text)
    symbol_table : SymbolTable — mutated in place

    Returns
    -------
    instructions : list of (original_line_number, instruction_type, text)
    """
    instructions = []   # real instructions only (no labels)
    rom_address = 0     # counts only real instructions

    for line_no, text in clean_lines:
        itype = instruction_type(text)

        if itype == LABEL:
            label_name = parse_label(text)

            # Feature 2: warn about duplicate labels
            if ACTIVE_FEATURE == 2 and symbol_table.contains(label_name):
                print(f"Warning: Line {line_no}: Duplicate label {label_name}")

            # Feature 0 and 1: silently skip duplicate (matches standard behaviour)
            if not symbol_table.contains(label_name):
                symbol_table.add_label(label_name, rom_address)
            # Labels do NOT increment the ROM counter

        else:
            instructions.append((line_no, itype, text))
            rom_address += 1

    return instructions


# ---------------------------------------------------------------------------
# Second Pass — translate instructions to binary
# ---------------------------------------------------------------------------

def second_pass(
    instructions: list[tuple[int, str, str]],
    symbol_table: SymbolTable,
) -> tuple[list[str], list[str]]:
    """
    Translate every real instruction to a 16-bit binary string.

    Parameters
    ----------
    instructions : output from first_pass
    symbol_table : SymbolTable — mutated for new variables

    Returns
    -------
    binary_lines : list of 16-bit strings, one per instruction
    errors       : list of error message strings (empty if no errors)
    """
    binary_lines = []
    errors = []

    for line_no, itype, text in instructions:
        binary = None
        error = None

        if itype == A_INSTRUCTION:
            binary, error = _translate_a(text, line_no, symbol_table)
        elif itype == C_INSTRUCTION:
            binary, error = _translate_c(text, line_no)

        if error:
            errors.append(error)
            # Feature 1: continue processing; skip this instruction
            if ACTIVE_FEATURE == 1:
                continue
            # Features 0 and 2: also continue (errors are collected and shown at end)
            continue

        if binary:
            binary_lines.append(binary)

    return binary_lines, errors


# ---------------------------------------------------------------------------
# A-instruction translation
# ---------------------------------------------------------------------------

def _translate_a(text: str, line_no: int, symbol_table: SymbolTable) -> tuple[str | None, str | None]:
    """
    Translate an A-instruction text (e.g. '@100', '@LOOP') to 16-bit binary.
    Returns (binary_string, None) on success or (None, error_message) on failure.
    """
    value_str = parse_a_instruction(text)  # strip the '@'

    if value_str.isdigit():
        # Numeric literal: @100
        numeric_value = int(value_str)
        try:
            bits = value_to_binary(numeric_value)
            return "0" + bits, None
        except ValueError as exc:
            return None, f"Line {line_no}: {exc}"
    else:
        # Symbolic reference: @LOOP, @sum, @SCREEN
        # Validate symbol name: must start with a letter or underscore,
        # and contain only alphanumeric characters, underscores, dots, or dollars.
        if not _valid_symbol(value_str):
            return None, f"Line {line_no}: Invalid symbol name '{value_str}'"

        address = symbol_table.get_or_allocate_variable(value_str)
        try:
            bits = value_to_binary(address)
            return "0" + bits, None
        except ValueError as exc:
            return None, f"Line {line_no}: {exc}"


# ---------------------------------------------------------------------------
# C-instruction translation
# ---------------------------------------------------------------------------

def _translate_c(text: str, line_no: int) -> tuple[str | None, str | None]:
    """
    Translate a C-instruction text (e.g. 'D=A', 'D;JGT') to 16-bit binary.
    Returns (binary_string, None) on success or (None, error_message) on failure.
    """
    dest, comp, jump = parse_c_instruction(text)

    comp_bits = translate_comp(comp)
    dest_bits = translate_dest(dest)
    jump_bits = translate_jump(jump)

    if comp_bits is None:
        return None, f"Line {line_no}: Invalid comp field '{comp}' in instruction '{text}'"
    if dest_bits is None:
        return None, f"Line {line_no}: Invalid dest field '{dest}' in instruction '{text}'"
    if jump_bits is None:
        return None, f"Line {line_no}: Invalid jump field '{jump}' in instruction '{text}'"

    # C-instruction format: 1 1 1 a c c c c c c d d d j j j
    return "111" + comp_bits + dest_bits + jump_bits, None


# ---------------------------------------------------------------------------
# Symbol name validation helper
# ---------------------------------------------------------------------------

def _valid_symbol(name: str) -> bool:
    """
    Return True if name is a valid Hack symbol.
    Valid symbols start with a letter, underscore, dot, or dollar sign,
    and contain only letters, digits, underscores, dots, or dollar signs.
    """
    if not name:
        return False
    if name[0].isdigit():
        return False
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.$:")
    return all(c in allowed for c in name)


# ---------------------------------------------------------------------------
# Feature 0 — Symbol Export
# ---------------------------------------------------------------------------

def export_symbols(symbol_table: SymbolTable, output_path: str) -> None:
    """
    Write all symbols (predefined + labels + variables) to a text file in a
    readable two-column format.
    """
    all_syms = symbol_table.all_symbols()
    # Sort: predefined first (address < 16384), then labels/variables by address
    sorted_syms = sorted(all_syms.items(), key=lambda kv: (kv[1], kv[0]))

    with open(output_path, "w") as fh:
        fh.write("=" * 40 + "\n")
        fh.write("  HACK ASSEMBLER — SYMBOL TABLE EXPORT\n")
        fh.write("=" * 40 + "\n")
        fh.write(f"{'Symbol':<20} {'Address':>8}\n")
        fh.write("-" * 40 + "\n")
        for symbol, address in sorted_syms:
            fh.write(f"{symbol:<20} {address:>8}\n")
        fh.write("=" * 40 + "\n")


# ---------------------------------------------------------------------------
# Main assembly entry point
# ---------------------------------------------------------------------------

def assemble(source_path: str) -> tuple[str, int, list[str]]:
    """
    Assemble a .asm file and write the resulting .hack file to the output folder.

    Parameters
    ----------
    source_path : path to the .asm source file

    Returns
    -------
    output_path      : path to the generated .hack file
    instruction_count: number of binary instructions written
    errors           : list of error/warning messages (may be empty)
    """
    # Ensure the output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Derive output file name
    base_name = os.path.splitext(os.path.basename(source_path))[0]
    output_path = os.path.join(OUTPUT_DIR, base_name + ".hack")

    # --- Read and clean the source ---
    clean_lines = load_clean_lines(source_path)

    # --- First pass: build symbol table ---
    symbol_table = SymbolTable()
    instructions = first_pass(clean_lines, symbol_table)

    # --- Second pass: translate to binary ---
    binary_lines, errors = second_pass(instructions, symbol_table)

    # --- Write output .hack file ---
    with open(output_path, "w") as fh:
        for line in binary_lines:
            fh.write(line + "\n")

    # --- Feature 0: export symbol table ---
    if ACTIVE_FEATURE == 0:
        export_symbols(symbol_table, SYMBOLS_FILE)

    return output_path, len(binary_lines), errors
