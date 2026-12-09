import pytest
from src.assembler import (
    parse_asm_line,
    encode_to_bytes,
    assemble_program,
    write_binary_file,
    OP_LOAD,
    OP_READ,
    OP_WRITE,
    OP_EQ,
    SIZE_LOAD,
    SIZE_READ,
    SIZE_WRITE,
    SIZE_EQ,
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


class TestEncodeToBytes:
    def test_encode_load_const(self):
        """Проверка кодирования LOAD_CONST."""
        ir = {"A": OP_LOAD, "B": 350, "C": 14}
        result = encode_to_bytes(ir)
        assert result == [0xEE, 0x15, 0x00, 0x00, 0x0E]
        assert len(result) == SIZE_LOAD

    def test_encode_read_mem(self):
        """Проверка кодирования READ_MEM."""
        ir = {"A": OP_READ, "B": 18, "C": 9}
        result = encode_to_bytes(ir)
        assert result == [0x28, 0x13]
        assert len(result) == SIZE_READ

    def test_encode_write_mem(self):
        """Проверка кодирования WRITE_MEM."""
        ir = {"A": OP_WRITE, "B": 821, "C": 15}
        result = encode_to_bytes(ir)
        assert result == [0x52, 0x33, 0x00, 0x1E]
        assert len(result) == SIZE_WRITE

    def test_encode_eq(self):
        """Проверка кодирования EQ."""
        ir = {"A": OP_EQ, "B": 6, "C": 31}
        result = encode_to_bytes(ir)
        assert result == [0x6F, 0x3E]
        assert len(result) == SIZE_EQ

    def test_encode_unknown_opcode(self):
        """Проверка кодирования неизвестного опкода."""
        ir = {"A": 999, "B": 0, "C": 0}
        result = encode_to_bytes(ir)
        assert result == []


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


class TestWriteBinaryFile:
    def test_write_binary_file(self, tmp_path):
        """Проверка записи бинарного файла."""
        ir_list = [
            {"A": OP_LOAD, "B": 350, "C": 14},
            {"A": OP_READ, "B": 18, "C": 9},
            {"A": OP_WRITE, "B": 821, "C": 15},
            {"A": OP_EQ, "B": 6, "C": 31},
        ]
        output_file = tmp_path / "output.bin"
        size = write_binary_file(ir_list, str(output_file))

        assert size == SIZE_LOAD + SIZE_READ + SIZE_WRITE + SIZE_EQ
        assert size == 5 + 2 + 4 + 2
        assert output_file.exists()
        assert output_file.stat().st_size == size

    def test_binary_content(self, tmp_path):
        """Проверка содержимого бинарного файла."""
        ir_list = [
            {"A": OP_LOAD, "B": 350, "C": 14},
            {"A": OP_READ, "B": 18, "C": 9},
        ]
        output_file = tmp_path / "output.bin"
        write_binary_file(ir_list, str(output_file))

        with open(output_file, "rb") as f:
            data = f.read()

        expected = bytes([
            0xEE, 0x15, 0x00, 0x00, 0x0E,
            0x28, 0x13,
        ])
        assert data == expected


class TestIntegration:
    def test_full_cycle(self, tmp_path):
        """Полный цикл: текст -> IR -> бинарный файл."""
        lines = [
            "LOAD_CONST 350, 14\n",
            "READ_MEM 18, 9\n",
            "WRITE_MEM 821, 15\n",
            "EQ 6, 31\n",
        ]
        ir_list = assemble_program(lines)
        output_file = tmp_path / "output.bin"
        size = write_binary_file(ir_list, str(output_file))

        assert size == 13
        with open(output_file, "rb") as f:
            data = f.read()

        expected = bytes([
            0xEE, 0x15, 0x00, 0x00, 0x0E,
            0x28, 0x13,
            0x52, 0x33, 0x00, 0x1E,
            0x6F, 0x3E,
        ])
        assert data == expected