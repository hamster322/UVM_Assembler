import pytest
from src.assembler import (
    OP_EQ,
    OP_LOAD,
    OP_READ,
    OP_WRITE,
    SIZE_EQ,
    SIZE_LOAD,
    SIZE_READ,
    SIZE_WRITE,
    assemble_program,
    encode_to_bytes,
    parse_asm_line,
    write_binary_file,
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

LOAD_BYTES = [0xEE, 0x15, 0x00, 0x00, 0x0E]
READ_BYTES = [0x28, 0x13]
WRITE_BYTES = [0x52, 0x33, 0x00, 0x1E]
EQ_BYTES = [0x6F, 0x3E]

FULL_PROGRAM_SIZE = 4
SHORT_PROGRAM_SIZE = 2

TOTAL_BINARY_SIZE = SIZE_LOAD + SIZE_READ + SIZE_WRITE + SIZE_EQ

UNKNOWN_OPCODE = 999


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


class TestEncodeToBytes:
    def test_encode_load_const(self):
        """Проверка кодирования LOAD_CONST."""
        ir = {"A": OP_LOAD, "B": LOAD_B, "C": LOAD_C}
        result = encode_to_bytes(ir)
        assert result == LOAD_BYTES
        assert len(result) == SIZE_LOAD

    def test_encode_read_mem(self):
        """Проверка кодирования READ_MEM."""
        ir = {"A": OP_READ, "B": READ_B, "C": READ_C}
        result = encode_to_bytes(ir)
        assert result == READ_BYTES
        assert len(result) == SIZE_READ

    def test_encode_write_mem(self):
        """Проверка кодирования WRITE_MEM."""
        ir = {"A": OP_WRITE, "B": WRITE_B, "C": WRITE_C}
        result = encode_to_bytes(ir)
        assert result == WRITE_BYTES
        assert len(result) == SIZE_WRITE

    def test_encode_eq(self):
        """Проверка кодирования EQ."""
        ir = {"A": OP_EQ, "B": EQ_B, "C": EQ_C}
        result = encode_to_bytes(ir)
        assert result == EQ_BYTES
        assert len(result) == SIZE_EQ

    def test_encode_unknown_opcode(self):
        """Проверка кодирования неизвестного опкода."""
        ir = {"A": UNKNOWN_OPCODE, "B": 0, "C": 0}
        result = encode_to_bytes(ir)
        assert result == []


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


class TestWriteBinaryFile:
    def test_write_binary_file(self, tmp_path):
        """Проверка записи бинарного файла."""
        ir_list = [
            {"A": OP_LOAD, "B": LOAD_B, "C": LOAD_C},
            {"A": OP_READ, "B": READ_B, "C": READ_C},
            {"A": OP_WRITE, "B": WRITE_B, "C": WRITE_C},
            {"A": OP_EQ, "B": EQ_B, "C": EQ_C},
        ]
        output_file = tmp_path / "output.bin"
        size = write_binary_file(ir_list, str(output_file))

        assert size == TOTAL_BINARY_SIZE
        assert output_file.exists()
        assert output_file.stat().st_size == size

    def test_binary_content(self, tmp_path):
        """Проверка содержимого бинарного файла."""
        ir_list = [
            {"A": OP_LOAD, "B": LOAD_B, "C": LOAD_C},
            {"A": OP_READ, "B": READ_B, "C": READ_C},
        ]
        output_file = tmp_path / "output.bin"
        write_binary_file(ir_list, str(output_file))

        with open(output_file, "rb") as f:
            data = f.read()

        expected = bytes(LOAD_BYTES + READ_BYTES)
        assert data == expected


class TestIntegration:
    def test_full_cycle(self, tmp_path):
        """Полный цикл: текст -> IR -> бинарный файл."""
        lines = [
            LOAD_LINE + "\n",
            READ_LINE + "\n",
            WRITE_LINE + "\n",
            EQ_LINE + "\n",
        ]
        ir_list = assemble_program(lines)
        output_file = tmp_path / "output.bin"
        size = write_binary_file(ir_list, str(output_file))

        assert size == TOTAL_BINARY_SIZE
        with open(output_file, "rb") as f:
            data = f.read()

        expected = bytes(
            LOAD_BYTES + READ_BYTES + WRITE_BYTES + EQ_BYTES
        )
        assert data == expected