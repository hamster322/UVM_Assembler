import pytest
from src.assembler import (
    parse_asm_line,
    assemble_program,
    format_ir_output,
    OP_LOAD,
    OP_READ,
    OP_WRITE,
    OP_EQ,
)

class TestParseAsmLine:
    def test_parse_load_const(self):
        """Проверка парсинга LOAD_CONST."""
        result = parse_asm_line("LOAD_CONST 350, 14")
        assert result["A"] == OP_LOAD
        assert result["B"] == 350
        assert result["C"] == 14

    def test_parse_read_mem(self):
        """Проверка парсинга READ_MEM."""
        result = parse_asm_line("READ_MEM 18, 9")
        assert result["A"] == OP_READ
        assert result["B"] == 18
        assert result["C"] == 9

    def test_parse_write_mem(self):
        """Проверка парсинга WRITE_MEM."""
        result = parse_asm_line("WRITE_MEM 821, 15")
        assert result["A"] == OP_WRITE
        assert result["B"] == 821
        assert result["C"] == 15

    def test_parse_eq(self):
        """Проверка парсинга EQ."""
        result = parse_asm_line("EQ 6, 31")
        assert result["A"] == OP_EQ
        assert result["B"] == 6
        assert result["C"] == 31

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
            "LOAD_CONST 350, 14\n",
            "READ_MEM 18, 9\n",
            "WRITE_MEM 821, 15\n",
            "EQ 6, 31\n",
        ]
        ir_list = assemble_program(lines)
        assert len(ir_list) == 4
        assert ir_list[0]["A"] == OP_LOAD
        assert ir_list[1]["A"] == OP_READ
        assert ir_list[2]["A"] == OP_WRITE
        assert ir_list[3]["A"] == OP_EQ

    def test_assemble_with_comments(self):
        """Сборка программы с комментариями."""
        lines = [
            "; Комментарий\n",
            "LOAD_CONST 350, 14\n",
            "\n",
            "; Ещё комментарий\n",
            "READ_MEM 18, 9\n",
        ]
        ir_list = assemble_program(lines)
        assert len(ir_list) == 2


class TestFormatIROutput:
    def test_format_load_const(self):
        """Формат вывода LOAD_CONST."""
        ir = {"A": OP_LOAD, "B": 350, "C": 14}
        result = format_ir_output(ir)
        assert result == "A=14, B=350, C=14"

    def test_format_read_mem(self):
        """Формат вывода READ_MEM."""
        ir = {"A": OP_READ, "B": 18, "C": 9}
        result = format_ir_output(ir)
        assert result == "A=8, B=18, C=9"

    def test_format_write_mem(self):
        """Формат вывода WRITE_MEM."""
        ir = {"A": OP_WRITE, "B": 821, "C": 15}
        result = format_ir_output(ir)
        assert result == "A=2, B=821, C=15"

    def test_format_eq(self):
        """Формат вывода EQ."""
        ir = {"A": OP_EQ, "B": 6, "C": 31}
        result = format_ir_output(ir)
        assert result == "A=15, B=6, C=31"


class TestIntegration:
    def test_full_cycle(self):
        """Полный цикл"""
        lines = [
            "LOAD_CONST 350, 14\n",
            "READ_MEM 18, 9\n",
            "WRITE_MEM 821, 15\n",
            "EQ 6, 31\n",
        ]
        ir_list = assemble_program(lines)

        expected = [
            "A=14, B=350, C=14",
            "A=8, B=18, C=9",
            "A=2, B=821, C=15",
            "A=15, B=6, C=31",
        ]

        for ir, exp in zip(ir_list, expected):
            assert format_ir_output(ir) == exp