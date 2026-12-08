import argparse

OP_LOAD = 14
OP_READ = 8
OP_WRITE = 2
OP_EQ = 15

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
    return field_str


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
        for i in range(len(ir_list)):
            print(f"\"{lines[i].rstrip()}\": {format_ir_output(ir_list[i])}")

if __name__ == "__main__":
    main()