# =============================================================================
# symbols.py — Symbol Table Management
# =============================================================================
# Manages:
#   - Predefined Hack symbols (SP, LCL, R0-R15, SCREEN, KBD, etc.)
#   - Labels discovered in the first pass
#   - User-defined variables allocated in the second pass
# =============================================================================

from config import VARIABLE_START_ADDRESS


def build_predefined_table():
    """
    Return a dictionary containing all predefined Hack symbols and their
    RAM/ROM addresses, as specified by the Nand to Tetris course.
    """
    table = {
        "SP":     0,
        "LCL":    1,
        "ARG":    2,
        "THIS":   3,
        "THAT":   4,
        "SCREEN": 16384,
        "KBD":    24576,
    }
    # R0 through R15 map to RAM addresses 0 through 15
    for i in range(16):
        table[f"R{i}"] = i
    return table


class SymbolTable:
    """
    Wraps the symbol dictionary and handles variable allocation.

    Usage:
        table = SymbolTable()
        table.add_label("LOOP", 10)
        address = table.get_address("LOOP")
        address = table.get_or_allocate_variable("sum")
    """

    def __init__(self):
        self._table = build_predefined_table()
        # Next available RAM address for a new user variable
        self._next_variable_address = VARIABLE_START_ADDRESS

    # ------------------------------------------------------------------
    # Label management (populated during first pass)
    # ------------------------------------------------------------------

    def add_label(self, name: str, rom_address: int) -> None:
        """Associate a label name with a ROM instruction address."""
        self._table[name] = rom_address

    def contains(self, name: str) -> bool:
        """Return True if the symbol is already in the table."""
        return name in self._table

    # ------------------------------------------------------------------
    # Address lookup
    # ------------------------------------------------------------------

    def get_address(self, name: str) -> int:
        """
        Return the address for a known symbol.
        Raises KeyError if the symbol is not in the table.
        """
        return self._table[name]

    def get_or_allocate_variable(self, name: str) -> int:
        """
        Return the address for a variable symbol.
        If the variable is not yet in the table, allocate the next
        available RAM address (starting at 16) and store it.
        """
        if name not in self._table:
            self._table[name] = self._next_variable_address
            self._next_variable_address += 1
        return self._table[name]

    # ------------------------------------------------------------------
    # Inspection / export
    # ------------------------------------------------------------------

    def all_symbols(self) -> dict:
        """Return a copy of the entire symbol table."""
        return dict(self._table)

    def user_symbols(self) -> dict:
        """
        Return only labels and variables — symbols that are not part of
        the predefined set.  Useful for Feature 0 (symbol export).
        """
        predefined = build_predefined_table()
        return {k: v for k, v in self._table.items() if k not in predefined}
