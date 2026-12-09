import pytest
from src.assembler import (
    OP_EQ,
    OP_LOAD,
    OP_READ,
    OP_WRITE,
    assemble_program,
    format_ir_output,
    parse_asm_line,
)
LOAD_B = 350
LOAD_C = 14
READ_B = 18
READ_C = 9
WRITE_B = 821
WRITE_C = 15
EQ_B = 6
EQ_C = 31

LOAD_LINE = "LOAD_CONST 350, 14"
READ_LINE = "READ_MEM 18, 9"
WRITE_LINE = "WRITE_MEM 821, 15"
EQ_LINE = "EQ 6, 31"

LOAD_IR = "A=14, B=350, C=14"
READ_IR = "A=8, B=18, C=9"
WRITE_IR = "A=2, B=821, C=15"
EQ_IR = "A=15, B=6, C=31"

FULL_PROGRAM_SIZE = 4
SHORT_PROGRAM_SIZE = 2

class TestParseAsmLine:
    def test_parse_load_const(self):
        """Проверка парсинга LOAD_CONST."""
        result = parse_asm_line(LOAD_LINE)
        assert result["A"] == OP_LOAD
        assert result["B"] == LOAD_B
        assert result["C"] == LOAD_C

    def test_parse_read_mem(self):
        """Проверка парсинга READ_MEM."""
        result = parse_asm_line(READ_LINE)
        assert result["A"] == OP_READ
        assert result["B"] == READ_B
        assert result["C"] == READ_C

    def test_parse_write_mem(self):
        """Проверка парсинга WRITE_MEM."""
        result = parse_asm_line(WRITE_LINE)
        assert result["A"] == OP_WRITE
        assert result["B"] == WRITE_B
        assert result["C"] == WRITE_C

    def test_parse_eq(self):
        """Проверка парсинга EQ."""
        result = parse_asm_line(EQ_LINE)
        assert result["A"] == OP_EQ
        assert result["B"] == EQ_B
        assert result["C"] == EQ_C

    def test_parse_empty_line(self):
        """Проверка парсинга пустой строки."""
        result = parse_asm_line("")
        assert result is None

    def test_parse_comment_line(self):
        """Проверка парсинга комментария."""
        result = parse_asm_line("; Это комментарий")
        assert result is None

    def test_parse_unknown_mnemonic(self):
        """Проверка обработки неизвестной мнемоники."""
        with pytest.raises(ValueError, match="Unknown mnemonic"):
            parse_asm_line("UNKNOWN 1, 2")


class TestAssembleProgram:
    def test_assemble_full_program(self):
        """Сборка полной тестовой программы."""
        lines = [
            LOAD_LINE + "\n",
            READ_LINE + "\n",
            WRITE_LINE + "\n",
            EQ_LINE + "\n",
        ]
        ir_list = assemble_program(lines)
        opcodes = [ir["A"] for ir in ir_list]
        assert len(ir_list) == FULL_PROGRAM_SIZE
        assert opcodes == [OP_LOAD, OP_READ, OP_WRITE, OP_EQ]

    def test_assemble_with_comments(self):
        """Сборка программы с комментариями."""
        lines = [
            "; Комментарий\n",
            LOAD_LINE + "\n",
            "\n",
            "; Ещё комментарий\n",
            READ_LINE + "\n",
        ]
        ir_list = assemble_program(lines)
        assert len(ir_list) == SHORT_PROGRAM_SIZE


class TestFormatIROutput:
    def test_format_load_const(self):
        """Формат вывода LOAD_CONST."""
        ir = {"A": OP_LOAD, "B": LOAD_B, "C": LOAD_C}
        assert format_ir_output(ir) == LOAD_IR

    def test_format_read_mem(self):
        """Формат вывода READ_MEM."""
        ir = {"A": OP_READ, "B": READ_B, "C": READ_C}
        assert format_ir_output(ir) == READ_IR

    def test_format_write_mem(self):
        """Формат вывода WRITE_MEM."""
        ir = {"A": OP_WRITE, "B": WRITE_B, "C": WRITE_C}
        assert format_ir_output(ir) == WRITE_IR

    def test_format_eq(self):
        """Формат вывода EQ."""
        ir = {"A": OP_EQ, "B": EQ_B, "C": EQ_C}
        assert format_ir_output(ir) == EQ_IR


class TestIntegration:
    def test_full_cycle(self):
        """Полный цикл: текст -> IR -> вывод."""
        lines = [
            LOAD_LINE + "\n",
            READ_LINE + "\n",
            WRITE_LINE + "\n",
            EQ_LINE + "\n",
        ]
        expected = [LOAD_IR, READ_IR, WRITE_IR, EQ_IR]
        ir_list = assemble_program(lines)
        for ir, exp in zip(ir_list, expected):
            assert format_ir_output(ir) == exp