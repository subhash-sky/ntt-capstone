# =============================================================================
# code.py — Binary Translation Tables
# =============================================================================
# Provides functions that translate the symbolic fields of a C-instruction
# (dest, comp, jump) into their 3-bit or 7-bit binary representations, and
# translates a numeric value into a 15-bit binary string for A-instructions.
#
# All mappings follow the official Nand to Tetris Hack specification.
# =============================================================================


# ---------------------------------------------------------------------------
# C-instruction field tables
# ---------------------------------------------------------------------------

# comp field → 7-bit string (a-bit + 6 c-bits)
COMP_TABLE = {
    # a=0  (uses A register)
    "0":   "0101010",
    "1":   "0111111",
    "-1":  "0111010",
    "D":   "0001100",
    "A":   "0110000",
    "!D":  "0001101",
    "!A":  "0110001",
    "-D":  "0001111",
    "-A":  "0110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "D+A": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "D|A": "0010101",
    # a=1  (uses M register — Memory)
    "M":   "1110000",
    "!M":  "1110001",
    "-M":  "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "D|M": "1010101",
}

# dest field → 3-bit string (d1 d2 d3)
DEST_TABLE = {
    "":    "000",   # no destination
    "M":   "001",   # Memory
    "D":   "010",   # D register
    "MD":  "011",   # Memory and D
    "DM":  "011",   # alias for MD (some assemblers write DM)
    "A":   "100",   # A register
    "AM":  "101",   # A and Memory
    "MA":  "101",   # alias for AM
    "AD":  "110",   # A and D
    "DA":  "110",   # alias for AD
    "AMD": "111",   # A, Memory, and D
    "ADM": "111",   # alias
    "DAM": "111",   # alias
    "DMA": "111",   # alias
    "MAD": "111",   # alias
    "MDA": "111",   # alias
}

# jump field → 3-bit string (j1 j2 j3)
JUMP_TABLE = {
    "":    "000",   # no jump
    "JGT": "001",   # jump if out > 0
    "JEQ": "010",   # jump if out = 0
    "JGE": "011",   # jump if out >= 0
    "JLT": "100",   # jump if out < 0
    "JNE": "101",   # jump if out ≠ 0
    "JLE": "110",   # jump if out <= 0
    "JMP": "111",   # unconditional jump
}


# ---------------------------------------------------------------------------
# Translation functions
# ---------------------------------------------------------------------------

def translate_dest(dest: str) -> str | None:
    """
    Convert a dest mnemonic to its 3-bit binary code.
    Returns None if the mnemonic is not recognised.
    """
    return DEST_TABLE.get(dest)


def translate_comp(comp: str) -> str | None:
    """
    Convert a comp mnemonic to its 7-bit binary code (a-bit + 6 c-bits).
    Returns None if the mnemonic is not recognised.
    """
    return COMP_TABLE.get(comp)


def translate_jump(jump: str) -> str | None:
    """
    Convert a jump mnemonic to its 3-bit binary code.
    Returns None if the mnemonic is not recognised.
    """
    return JUMP_TABLE.get(jump)


def value_to_binary(value: int) -> str:
    """
    Convert a non-negative integer to a 15-bit binary string (zero-padded).
    Used for the vvvvvvvvvvvvvvv part of an A-instruction.

    Raises ValueError if the value is negative or exceeds 32767 (2^15 - 1).
    """
    if value < 0:
        raise ValueError(f"A-instruction value cannot be negative: {value}")
    if value > 32767:
        raise ValueError(f"A-instruction value {value} exceeds 15-bit maximum (32767)")
    return format(value, "015b")
