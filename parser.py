# =============================================================================
# parser.py — Source File Parser
# =============================================================================
# Responsible for:
#   - Reading the .asm source file
#   - Stripping comments and blank lines
#   - Classifying each instruction as A_INSTRUCTION, C_INSTRUCTION, or LABEL
#   - Extracting the relevant fields (symbol, dest, comp, jump)
# =============================================================================

import re

# Instruction type constants
A_INSTRUCTION = "A_INSTRUCTION"   # @value or @symbol
C_INSTRUCTION = "C_INSTRUCTION"   # dest=comp;jump
LABEL         = "LABEL"           # (SYMBOL)


def strip_line(line: str) -> str:
    """
    Remove inline comments and surrounding whitespace from a single line.
    Returns an empty string if the line contains only a comment or whitespace.
    """
    # Remove everything from '//' onward, then strip whitespace
    line = line.split("//")[0].strip()
    return line


def load_clean_lines(filepath: str) -> list[tuple[int, str]]:
    """
    Read the .asm file and return a list of (original_line_number, clean_text)
    tuples for every non-empty instruction line.

    original_line_number is 1-based so error messages match a text editor.
    """
    clean = []
    with open(filepath, "r", encoding="utf-8", errors="ignore") as fh:
        for line_number, raw_line in enumerate(fh, start=1):
            text = strip_line(raw_line)
            if text:  # skip blank lines and pure comment lines
                clean.append((line_number, text))
    return clean


def instruction_type(text: str) -> str:
    """
    Return the type of a cleaned instruction text.

    Rules:
      - Starts with '@'          → A_INSTRUCTION
      - Surrounded by '(' and ')'→ LABEL
      - Anything else            → C_INSTRUCTION
    """
    if text.startswith("@"):
        return A_INSTRUCTION
    if text.startswith("(") and text.endswith(")"):
        return LABEL
    return C_INSTRUCTION


def parse_a_instruction(text: str) -> str:
    """
    Extract the value or symbol from an A-instruction.
    '@100'   → '100'
    '@LOOP'  → 'LOOP'
    """
    return text[1:]  # remove the leading '@'


def parse_label(text: str) -> str:
    """
    Extract the symbol name from a label pseudo-instruction.
    '(LOOP)' → 'LOOP'
    """
    return text[1:-1]  # remove '(' and ')'


def parse_c_instruction(text: str) -> tuple[str, str, str]:
    """
    Split a C-instruction into (dest, comp, jump) strings.

    Format: dest=comp;jump
    dest and jump are optional — return empty string when absent.

    Examples:
        'D=A'       → ('D',  'A',   '')
        'D;JGT'     → ('',   'D',   'JGT')
        'AMD=D+1'   → ('AMD','D+1', '')
        'D=D+1;JEQ' → ('D',  'D+1', 'JEQ')
        '0;JMP'     → ('',   '0',   'JMP')
    """
    dest = ""
    jump = ""
    comp = text

    # Separate jump part (after ';')
    if ";" in comp:
        comp, jump = comp.split(";", 1)
        jump = jump.strip()

    # Separate dest part (before '=')
    if "=" in comp:
        dest, comp = comp.split("=", 1)
        dest = dest.strip()

    comp = comp.strip()
    return dest, comp, jump
