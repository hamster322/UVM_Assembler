import argparse
import struct

OP_LOAD = 14
OP_READ = 8
OP_WRITE = 2
OP_EQ = 15
SIZE_LOAD = 5
SIZE_READ = 2
SIZE_WRITE = 4
SIZE_EQ = 2


def parse_asm_line(line):
    """Разбирает одну строку ассемблера в промежуточное представление."""
    stripped = line.strip()

    if not stripped or stripped.startswith(";"):
        return None

    parts = stripped.split()
    mnemonic = parts[0].upper()
    args = [int(x.strip(',')) for x in parts[1:]]

    if mnemonic == "LOAD_CONST":
        return {"A": OP_LOAD, "B": args[0], "C": args[1]}
    if mnemonic == "READ_MEM":
        return {"A": OP_READ, "B": args[0], "C": args[1]}
    if mnemonic == "WRITE_MEM":
        return {"A": OP_WRITE, "B": args[0], "C": args[1]}
    if mnemonic == "EQ":
        return {"A": OP_EQ, "B": args[0], "C": args[1]}

    raise ValueError(f"Unknown mnemonic: {mnemonic}")

def encode_to_bytes(ir_dict):
    """Кодирует IR-команду в список байт."""
    a = ir_dict["A"]
    b = ir_dict.get("B", 0)
    c = ir_dict.get("C", 0)

    if a == OP_LOAD:
        val = a | (b << 4) | (c << 32)
        size = SIZE_LOAD
    elif a == OP_READ:
        val = a | (b << 4) | (c << 9)
        size = SIZE_READ
    elif a == OP_WRITE:
        val = a | (b << 4) | (c << 25)
        size = SIZE_WRITE
    elif a == OP_EQ:
        val = a | (b << 4) | (c << 9)
        size = SIZE_EQ
    else:
        return []

    return [(val >> (8 * i)) & 0xFF for i in range(size)]

def assemble_program(lines):
    """Транслирует список строк в список IR-словарей."""
    ir_list = []
    for line in lines:
        ir = parse_asm_line(line)
        if ir is not None:
            ir_list.append(ir)
    return ir_list


def format_ir_output(ir_dict):
    """Форматирует вывод IR в формате полей и значений спецификации."""
    fields = [f"{k}={v}" for k, v in ir_dict.items()]
    field_str = ", ".join(fields)

    bytes_list = encode_to_bytes(ir_dict)
    hex_str = ", ".join(f"0x{b:02X}" for b in bytes_list)

    return f"Тест({field_str}):\n{hex_str}"

def write_binary_file(ir_list, output_path):
    """Записывает программу в двоичный файл и возвращает размер."""
    with open(output_path, "wb") as f:
        for ir in ir_list:
            bytes_list = encode_to_bytes(ir)
            for b in bytes_list:
                f.write(struct.pack("B", b))
    return sum(len(encode_to_bytes(ir)) for ir in ir_list)

def main():
    parser = argparse.ArgumentParser(description="УВМ Ассемблер")
    parser.add_argument("source", help="Путь к исходному файлу")
    parser.add_argument("output", help="Путь к файлу-результату")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    with open(args.source, "r", encoding="utf-8") as f:
        lines = f.readlines()

    ir_list = assemble_program(lines)

    if args.test:
        for ir in ir_list:
            print(format_ir_output(ir))
        print()

    size = write_binary_file(ir_list, args.output)
    print(f"Размер двоичного файла: {size} байт")


if __name__ == "__main__":
    main()