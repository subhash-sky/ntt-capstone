# =============================================================================
# config.py — Project Configuration
# =============================================================================
# Change the value of K to your assigned student number.
# The assembler automatically selects the extra feature based on K mod 3:
#
#   K mod 3 == 0  →  Feature 0: Symbol Export  (saves symbols.txt)
#   K mod 3 == 1  →  Feature 1: Error Handling (graceful invalid-instruction errors)
#   K mod 3 == 2  →  Feature 2: Duplicate Label Warning
#
# Example: K = 45  →  45 mod 3 = 0  →  Symbol Export is active.
# =============================================================================

K = 45  # <-- Change this to your student roll-number / assigned K value

# Derived: which feature is active
ACTIVE_FEATURE = K % 3

# Human-readable feature names (used in CLI output)
FEATURE_NAMES = {
    0: "Symbol Export (K mod 3 = 0)",
    1: "Error Handling (K mod 3 = 1)",
    2: "Duplicate Label Warning (K mod 3 = 2)",
}

# Output directory for assembled .hack files
OUTPUT_DIR = "output"

# Path for the symbol export file (Feature 0)
SYMBOLS_FILE = "symbols.txt"

# RAM address at which user-defined variables start
VARIABLE_START_ADDRESS = 16
