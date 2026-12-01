# =============================================================================
# tests/test_assembler.py — Automated Test Suite
# =============================================================================
# Tests every significant component of the assembler:
#   - A-instruction binary conversion
#   - C-instruction binary conversion
#   - Label handling (first pass)
#   - Variable allocation (second pass)
#   - Predefined symbols
#   - Comment removal
#   - Blank-line handling
#   - Invalid instruction detection
#   - Duplicate label detection (Feature 2)
#   - Output bit-width validation (every output line must be exactly 16 chars)
#   - K mod 3 feature selection (config check)
# =============================================================================

import sys
import os
import unittest

# Make sure the project root is on the import path when tests are run directly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from parser import (
    strip_line,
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
from symbols import SymbolTable
from assembler import first_pass, second_pass, assemble
import config


# =============================================================================
# 1. Parser tests
# =============================================================================

class TestStripLine(unittest.TestCase):

    def test_removes_inline_comment(self):
        self.assertEqual(strip_line("D=A  // set D"), "D=A")

    def test_removes_full_comment_line(self):
        self.assertEqual(strip_line("// this is a comment"), "")

    def test_strips_whitespace(self):
        self.assertEqual(strip_line("   @10   "), "@10")

    def test_blank_line(self):
        self.assertEqual(strip_line("   "), "")

    def test_no_comment(self):
        self.assertEqual(strip_line("D=D+A"), "D=D+A")


class TestInstructionType(unittest.TestCase):

    def test_a_instruction_numeric(self):
        self.assertEqual(instruction_type("@100"), A_INSTRUCTION)

    def test_a_instruction_symbolic(self):
        self.assertEqual(instruction_type("@LOOP"), A_INSTRUCTION)

    def test_label(self):
        self.assertEqual(instruction_type("(LOOP)"), LABEL)

    def test_c_instruction_dest_comp(self):
        self.assertEqual(instruction_type("D=A"), C_INSTRUCTION)

    def test_c_instruction_comp_jump(self):
        self.assertEqual(instruction_type("D;JGT"), C_INSTRUCTION)

    def test_c_instruction_full(self):
        self.assertEqual(instruction_type("AMD=D+1;JEQ"), C_INSTRUCTION)


class TestParseAInstruction(unittest.TestCase):

    def test_numeric(self):
        self.assertEqual(parse_a_instruction("@42"), "42")

    def test_symbol(self):
        self.assertEqual(parse_a_instruction("@SCREEN"), "SCREEN")


class TestParseLabel(unittest.TestCase):

    def test_simple_label(self):
        self.assertEqual(parse_label("(END)"), "END")

    def test_label_with_underscore(self):
        self.assertEqual(parse_label("(INFINITE_LOOP)"), "INFINITE_LOOP")


class TestParseCInstruction(unittest.TestCase):

    def test_dest_comp(self):
        self.assertEqual(parse_c_instruction("D=A"), ("D", "A", ""))

    def test_comp_jump(self):
        self.assertEqual(parse_c_instruction("D;JGT"), ("", "D", "JGT"))

    def test_dest_comp_jump(self):
        self.assertEqual(parse_c_instruction("D=D+1;JEQ"), ("D", "D+1", "JEQ"))

    def test_no_dest_no_jump(self):
        # Unusual but valid — just a comp
        self.assertEqual(parse_c_instruction("D+A"), ("", "D+A", ""))

    def test_unconditional_jump(self):
        self.assertEqual(parse_c_instruction("0;JMP"), ("", "0", "JMP"))

    def test_amd_dest(self):
        self.assertEqual(parse_c_instruction("AMD=D+1"), ("AMD", "D+1", ""))


# =============================================================================
# 2. Code (binary translation) tests
# =============================================================================

class TestValueToBinary(unittest.TestCase):

    def test_zero(self):
        self.assertEqual(value_to_binary(0), "0" * 15)

    def test_two(self):
        self.assertEqual(value_to_binary(2), "000000000000010")

    def test_max_value(self):
        self.assertEqual(value_to_binary(32767), "1" * 15)

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            value_to_binary(-1)

    def test_overflow_raises(self):
        with self.assertRaises(ValueError):
            value_to_binary(32768)

    def test_always_15_bits(self):
        for n in [0, 1, 100, 1000, 16384, 32767]:
            self.assertEqual(len(value_to_binary(n)), 15)


class TestTranslateDest(unittest.TestCase):

    def test_empty(self):
        self.assertEqual(translate_dest(""), "000")

    def test_M(self):
        self.assertEqual(translate_dest("M"), "001")

    def test_D(self):
        self.assertEqual(translate_dest("D"), "010")

    def test_MD(self):
        self.assertEqual(translate_dest("MD"), "011")

    def test_A(self):
        self.assertEqual(translate_dest("A"), "100")

    def test_AM(self):
        self.assertEqual(translate_dest("AM"), "101")

    def test_AD(self):
        self.assertEqual(translate_dest("AD"), "110")

    def test_AMD(self):
        self.assertEqual(translate_dest("AMD"), "111")

    def test_invalid(self):
        self.assertIsNone(translate_dest("XYZ"))


class TestTranslateComp(unittest.TestCase):

    def test_zero(self):
        self.assertEqual(translate_comp("0"), "0101010")

    def test_one(self):
        self.assertEqual(translate_comp("1"), "0111111")

    def test_D(self):
        self.assertEqual(translate_comp("D"), "0001100")

    def test_A(self):
        self.assertEqual(translate_comp("A"), "0110000")

    def test_M(self):
        self.assertEqual(translate_comp("M"), "1110000")

    def test_D_plus_A(self):
        self.assertEqual(translate_comp("D+A"), "0000010")

    def test_D_plus_M(self):
        self.assertEqual(translate_comp("D+M"), "1000010")

    def test_invalid(self):
        self.assertIsNone(translate_comp("INVALID"))

    def test_all_comp_produce_7_bits(self):
        from code import COMP_TABLE
        for mnemonic, bits in COMP_TABLE.items():
            self.assertEqual(len(bits), 7, f"Comp '{mnemonic}' should be 7 bits")


class TestTranslateJump(unittest.TestCase):

    def test_empty(self):
        self.assertEqual(translate_jump(""), "000")

    def test_JMP(self):
        self.assertEqual(translate_jump("JMP"), "111")

    def test_JGT(self):
        self.assertEqual(translate_jump("JGT"), "001")

    def test_JEQ(self):
        self.assertEqual(translate_jump("JEQ"), "010")

    def test_invalid(self):
        self.assertIsNone(translate_jump("JUMP"))


# =============================================================================
# 3. Symbol table tests
# =============================================================================

class TestSymbolTable(unittest.TestCase):

    def test_predefined_SP(self):
        st = SymbolTable()
        self.assertEqual(st.get_address("SP"), 0)

    def test_predefined_R0(self):
        st = SymbolTable()
        self.assertEqual(st.get_address("R0"), 0)

    def test_predefined_R15(self):
        st = SymbolTable()
        self.assertEqual(st.get_address("R15"), 15)

    def test_predefined_SCREEN(self):
        st = SymbolTable()
        self.assertEqual(st.get_address("SCREEN"), 16384)

    def test_predefined_KBD(self):
        st = SymbolTable()
        self.assertEqual(st.get_address("KBD"), 24576)

    def test_add_label(self):
        st = SymbolTable()
        st.add_label("LOOP", 10)
        self.assertEqual(st.get_address("LOOP"), 10)

    def test_variable_allocation_starts_at_16(self):
        st = SymbolTable()
        addr = st.get_or_allocate_variable("myVar")
        self.assertEqual(addr, 16)

    def test_variable_allocation_increments(self):
        st = SymbolTable()
        st.get_or_allocate_variable("a")
        addr_b = st.get_or_allocate_variable("b")
        self.assertEqual(addr_b, 17)

    def test_variable_same_name_same_address(self):
        st = SymbolTable()
        addr1 = st.get_or_allocate_variable("x")
        addr2 = st.get_or_allocate_variable("x")
        self.assertEqual(addr1, addr2)

    def test_contains_predefined(self):
        st = SymbolTable()
        self.assertTrue(st.contains("KBD"))

    def test_not_contains_unknown(self):
        st = SymbolTable()
        self.assertFalse(st.contains("UNKNOWN"))


# =============================================================================
# 4. First-pass / label tests
# =============================================================================

class TestFirstPass(unittest.TestCase):

    def _run_first_pass(self, lines_text):
        """Helper: parse a list of raw text lines into clean tuples and run first pass."""
        from parser import strip_line, instruction_type
        clean = []
        for i, text in enumerate(lines_text, start=1):
            stripped = strip_line(text)
            if stripped:
                clean.append((i, stripped))
        st = SymbolTable()
        instructions = first_pass(clean, st)
        return instructions, st

    def test_label_stored_at_correct_rom_address(self):
        lines = ["@2", "D=A", "(LOOP)", "@LOOP"]
        instructions, st = self._run_first_pass(lines)
        self.assertEqual(st.get_address("LOOP"), 2)   # 2 real instructions before label

    def test_label_does_not_appear_in_instructions(self):
        lines = ["@2", "(END)", "D=A"]
        instructions, st = self._run_first_pass(lines)
        texts = [text for _, _, text in instructions]
        self.assertNotIn("(END)", texts)

    def test_instruction_count_excludes_labels(self):
        lines = ["@1", "(LABEL_A)", "@2", "(LABEL_B)", "D=A"]
        instructions, st = self._run_first_pass(lines)
        self.assertEqual(len(instructions), 3)  # @1, @2, D=A

    def test_duplicate_label_does_not_overwrite(self):
        # First declaration wins
        lines = ["@1", "(LOOP)", "@2", "(LOOP)"]
        instructions, st = self._run_first_pass(lines)
        self.assertEqual(st.get_address("LOOP"), 1)


# =============================================================================
# 5. Second-pass / full translation tests
# =============================================================================

class TestSecondPass(unittest.TestCase):

    def _assemble_text(self, lines_text):
        """Helper: build instruction list and run second pass."""
        from parser import strip_line
        clean = []
        for i, text in enumerate(lines_text, start=1):
            stripped = strip_line(text)
            if stripped:
                clean.append((i, stripped))
        st = SymbolTable()
        instructions = first_pass(clean, st)
        binary_lines, errors = second_pass(instructions, st)
        return binary_lines, errors, st

    def test_a_instruction_numeric(self):
        binary, errors, _ = self._assemble_text(["@2"])
        self.assertEqual(binary[0], "0000000000000010")

    def test_a_instruction_zero(self):
        binary, errors, _ = self._assemble_text(["@0"])
        self.assertEqual(binary[0], "0" * 16)

    def test_a_instruction_predefined_symbol(self):
        # @SCREEN should produce address 16384
        binary, errors, _ = self._assemble_text(["@SCREEN"])
        expected = "0" + format(16384, "015b")
        self.assertEqual(binary[0], expected)

    def test_a_instruction_variable_allocated(self):
        binary, errors, st = self._assemble_text(["@newVar"])
        self.assertEqual(st.get_address("newVar"), 16)
        expected = "0" + format(16, "015b")
        self.assertEqual(binary[0], expected)

    def test_c_instruction_D_equals_A(self):
        # D=A  → 111 0110000 010 000
        binary, errors, _ = self._assemble_text(["D=A"])
        self.assertEqual(binary[0], "1110110000010000")

    def test_c_instruction_D_semicolon_JGT(self):
        # D;JGT → 111 0001100 000 001
        binary, errors, _ = self._assemble_text(["D;JGT"])
        self.assertEqual(binary[0], "1110001100000001")

    def test_c_instruction_M_equals_D(self):
        # M=D → 111 0001100 001 000
        binary, errors, _ = self._assemble_text(["M=D"])
        self.assertEqual(binary[0], "1110001100001000")

    def test_c_instruction_zero_JMP(self):
        # 0;JMP → 111 0101010 000 111
        binary, errors, _ = self._assemble_text(["0;JMP"])
        self.assertEqual(binary[0], "1110101010000111")

    def test_add_program(self):
        """The classic Add.asm should produce exactly 6 instructions."""
        lines = [
            "@2", "D=A", "@3", "D=D+A", "@0", "M=D"
        ]
        binary, errors, _ = self._assemble_text(lines)
        self.assertEqual(len(binary), 6)
        self.assertEqual(len(errors), 0)

    def test_all_outputs_are_16_bits(self):
        lines = [
            "@2", "D=A", "@3", "D=D+A", "@0", "M=D",
            "@SCREEN", "M=-1", "D;JGT", "0;JMP",
        ]
        binary, errors, _ = self._assemble_text(lines)
        for i, line in enumerate(binary):
            self.assertEqual(len(line), 16, f"Line {i}: '{line}' is not 16 bits")

    def test_all_outputs_are_binary(self):
        lines = ["@2", "D=A", "@SCREEN", "M=-1"]
        binary, errors, _ = self._assemble_text(lines)
        for line in binary:
            self.assertTrue(all(c in "01" for c in line), f"Non-binary char in '{line}'")


# =============================================================================
# 6. Comment and blank-line handling tests
# =============================================================================

class TestCommentAndBlankHandling(unittest.TestCase):

    def test_comment_only_line_ignored(self):
        from parser import load_clean_lines
        import tempfile, os
        content = "// only a comment\n\n@2\n"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".asm", delete=False) as f:
            f.write(content)
            path = f.name
        try:
            lines = load_clean_lines(path)
            self.assertEqual(len(lines), 1)
            self.assertEqual(lines[0][1], "@2")
        finally:
            os.unlink(path)

    def test_inline_comment_stripped(self):
        from parser import load_clean_lines
        import tempfile, os
        content = "D=A  // set D to A\n"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".asm", delete=False) as f:
            f.write(content)
            path = f.name
        try:
            lines = load_clean_lines(path)
            self.assertEqual(lines[0][1], "D=A")
        finally:
            os.unlink(path)


# =============================================================================
# 7. Invalid instruction error detection tests
# =============================================================================

class TestErrorHandling(unittest.TestCase):

    def _assemble_text(self, lines_text):
        from parser import strip_line
        clean = []
        for i, text in enumerate(lines_text, start=1):
            stripped = strip_line(text)
            if stripped:
                clean.append((i, stripped))
        st = SymbolTable()
        instructions = first_pass(clean, st)
        binary_lines, errors = second_pass(instructions, st)
        return binary_lines, errors

    def test_invalid_comp_field_produces_error(self):
        _, errors = self._assemble_text(["D=INVALID"])
        self.assertTrue(len(errors) > 0)
        self.assertIn("comp", errors[0].lower())

    def test_invalid_jump_field_produces_error(self):
        _, errors = self._assemble_text(["D;JUMP"])
        self.assertTrue(len(errors) > 0)

    def test_invalid_instructions_do_not_appear_in_output(self):
        binary, errors = self._assemble_text(["@2", "D=BADCOMP", "D=A"])
        # Only the two valid instructions should appear
        self.assertEqual(len(binary), 2)

    def test_line_number_in_error_message(self):
        _, errors = self._assemble_text(["@2", "D=A", "X=GARBAGE"])
        self.assertTrue(any("3" in e for e in errors))


# =============================================================================
# 8. Full-file assembly integration tests
# =============================================================================

class TestFullAssembly(unittest.TestCase):

    def _get_test_file(self, name):
        return os.path.join(
            os.path.dirname(__file__), "..", "test_files", name
        )

    def test_add_asm_produces_hack_file(self):
        output, count, errors = assemble(self._get_test_file("Add.asm"))
        self.assertTrue(os.path.isfile(output))
        self.assertEqual(count, 6)
        self.assertEqual(errors, [])

    def test_max_asm_no_errors(self):
        _, _, errors = assemble(self._get_test_file("Max.asm"))
        self.assertEqual(errors, [])

    def test_rect_asm_no_errors(self):
        _, _, errors = assemble(self._get_test_file("Rect.asm"))
        self.assertEqual(errors, [])

    def test_pong_asm_no_errors(self):
        _, _, errors = assemble(self._get_test_file("Pong.asm"))
        self.assertEqual(errors, [])

    def test_hack_output_all_16_bit_lines(self):
        output_path, _, _ = assemble(self._get_test_file("Add.asm"))
        with open(output_path) as f:
            lines = f.read().splitlines()
        for line in lines:
            self.assertEqual(len(line), 16, f"Output line '{line}' is not 16 bits")

    def test_hack_output_only_binary_chars(self):
        output_path, _, _ = assemble(self._get_test_file("Add.asm"))
        with open(output_path) as f:
            lines = f.read().splitlines()
        for line in lines:
            self.assertTrue(all(c in "01" for c in line))


# =============================================================================
# 9. K mod 3 feature selection test
# =============================================================================

class TestKMod3Feature(unittest.TestCase):

    def test_active_feature_is_k_mod_3(self):
        self.assertEqual(config.ACTIVE_FEATURE, config.K % 3)

    def test_feature_names_covers_all_three(self):
        self.assertIn(0, config.FEATURE_NAMES)
        self.assertIn(1, config.FEATURE_NAMES)
        self.assertIn(2, config.FEATURE_NAMES)

    def test_active_feature_name_exists(self):
        self.assertIn(config.ACTIVE_FEATURE, config.FEATURE_NAMES)


# =============================================================================
# 10. Add.asm known-good output test
# =============================================================================

class TestAddAsmKnownOutput(unittest.TestCase):
    """
    Verify the exact binary output for Add.asm against the official
    Nand to Tetris expected output.
    """

    EXPECTED = [
        "0000000000000010",   # @2
        "1110110000010000",   # D=A
        "0000000000000011",   # @3
        "1110000010010000",   # D=D+A
        "0000000000000000",   # @0
        "1110001100001000",   # M=D
    ]

    def test_add_asm_exact_output(self):
        source = os.path.join(
            os.path.dirname(__file__), "..", "test_files", "Add.asm"
        )
        output_path, count, errors = assemble(source)
        self.assertEqual(errors, [])
        with open(output_path) as f:
            lines = f.read().splitlines()
        self.assertEqual(lines, self.EXPECTED)


if __name__ == "__main__":
    unittest.main(verbosity=2)
