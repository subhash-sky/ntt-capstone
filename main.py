# =============================================================================
# main.py — Command-Line Interface for the Hack Assembler
# =============================================================================
# Usage:
#   python main.py test_files/Add.asm      ← assemble a specific file
#   python main.py                          ← interactive menu
# =============================================================================

import sys
import os

from assembler import assemble
from config import ACTIVE_FEATURE, FEATURE_NAMES

# Sample programs available from the interactive menu
SAMPLE_FILES = [
    "test_files/Add.asm",
    "test_files/Max.asm",
    "test_files/Rect.asm",
    "test_files/Pong.asm",
]

BANNER = """
========================================
        HACK ASSEMBLER IN PYTHON
========================================
"""


def print_banner():
    print(BANNER)


def run_assembler(source_path: str) -> None:
    """Assemble one file and print a summary report."""
    print_banner()

    # Validate that the source file exists
    if not os.path.isfile(source_path):
        print(f"Error: File not found: '{source_path}'")
        sys.exit(1)

    if not source_path.endswith(".asm"):
        print(f"Error: Expected a .asm file, got: '{source_path}'")
        sys.exit(1)

    print(f"Input:  {source_path}")

    try:
        output_path, count, errors = assemble(source_path)
    except Exception as exc:
        print(f"\nAssembly failed with an unexpected error:\n  {exc}")
        sys.exit(1)

    print(f"Output: {output_path}\n")

    # Print any errors or warnings collected during assembly
    if errors:
        print("--- Issues found during assembly ---")
        for msg in errors:
            print(f"  {msg}")
        print()

    print(f"Instructions assembled : {count}")
    print(f"Extra feature active   : {FEATURE_NAMES[ACTIVE_FEATURE]}")

    # Feature 0 confirmation
    if ACTIVE_FEATURE == 0:
        from config import SYMBOLS_FILE
        print(f"Symbol table exported  : {SYMBOLS_FILE}")

    if errors:
        print("\nAssembly completed with warnings/errors (see above).")
    else:
        print("\nAssembly completed successfully!")

    print("========================================")


def interactive_menu() -> str:
    """
    Show a numbered menu of sample programs and return the chosen file path.
    """
    print_banner()
    print("No input file specified. Please select a sample program:\n")
    for i, path in enumerate(SAMPLE_FILES, start=1):
        exists = "✓" if os.path.isfile(path) else "✗ (missing)"
        print(f"  [{i}] {path}  {exists}")
    print(f"  [0] Exit\n")

    while True:
        choice = input("Enter your choice: ").strip()
        if choice == "0":
            print("Goodbye!")
            sys.exit(0)
        if choice.isdigit() and 1 <= int(choice) <= len(SAMPLE_FILES):
            return SAMPLE_FILES[int(choice) - 1]
        print(f"  Invalid choice. Enter a number between 0 and {len(SAMPLE_FILES)}.")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    if len(sys.argv) >= 2:
        # File path provided on the command line
        run_assembler(sys.argv[1])
    else:
        # Interactive menu
        chosen_file = interactive_menu()
        run_assembler(chosen_file)
