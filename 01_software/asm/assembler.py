import sys
from pprint import pprint
from instruction_table import instruction_table

DATA_SIZES = {
  ".byte": 1, 
  ".half": 2,
  ".word": 4,
  ".dword": 8,
}
SECTION_BASES = {
  ".text":    0x000,
  ".rodata":  0x100,
  ".data":    0x200,
  ".bss":     0x300,
}

def register_number(register):
  return int(register[1:])

def read_file(input_filename):
  with open(input_filename, "r") as file:
    lines = file.readlines()

  program_lines = []

  for line in lines:
    line = line.split("#")[0]
    line = line.strip()

    if not line:
      continue

    program_lines.append(line)

  return program_lines

def tokenize(program):
  tokens = []

  for line in program:
    line = line.replace(",", " ")
    line = line.replace("(", " ")
    line = line.replace(")", " ")
    tokens.append(line.split())

  return tokens

def expand_pseudo(tokens):
  tokens_expand = []

  for token in tokens:
    if token[0] == "li":
      rd = token[1]
      value = int(token[2], 0)

      if -2048 <= value and value <= 2047:
        tokens_expand.append(["addi", rd, "x0", str(value)])
      else:
        upper_val = (value + 0x800 >> 12)
        lower_val = value - (upper_val << 12)

        tokens_expand.append(["lui", rd, str(upper_val)])
        if (lower_val != 0):
          tokens_expand.append(["addi", rd, rd, str(lower_val)])

    elif token[0] == "la":
      tokens_expand.append(token);

    elif token[0] == "j":
      tokens_expand.append(["jal", "x0", token[1]])

    elif token[0] == "call":
      tokens_expand.append(token);

    elif token[0] == "ret":
      tokens_expand.append(["jalr", "x0", "0", "x1"])

    else:
      tokens_expand.append(token)

  return tokens_expand

def section_name(token):
  if token[0] == ".section":
    return token[1]
  if len(token) == 1 and token[0] in SECTION_BASES:
    return token[0]
  return None

def first_pass(tokens):
  offsets = dict.fromkeys(SECTION_BASES, 0)
  symbols = {}
  section = ".text"

  for token in tokens:
    new_section = section_name(token)
    if new_section is not None:
      if new_section not in offsets:
        raise ValueError(f"unknown section: {new_section}")
      section = new_section
      continue

    if len(token) == 3 and token[1] == "=":
      symbols[token[0]] = int(token[2], 0)
      continue

    if token[0].endswith(":"):
      symbols[token[0][:-1]] = {"section": section, "offset": offsets[section]}
      token = token[1:]
      if not token:
        continue

    op = token[0]
    if op in DATA_SIZES:
      offsets[section] += DATA_SIZES[op] * (len(token) - 1)
    elif op == ".space":
      size = int(token[1], 0)
      if size < 0:
        raise ValueError("negative .space size")
      offsets[section] += size
    elif op in ("la", "call"):
      offsets[section] += 8
    else:
      offsets[section] += 4

  return symbols, offsets

def assemble_sections(tokens, symbols, section_sizes):
  data = {name: bytearray() for name in SECTION_BASES if name != ".bss"}
  program = {
    "symbols": symbols,
    "section_size": section_sizes,
    "section_data": data,
    "relocations": [],
  }
  text_tokens = []
  section = ".text"

  for token in tokens:
    new_section = section_name(token)
    if new_section is not None:
      section = new_section
      continue

    if len(token) == 3 and token[1] == "=":
      continue

    if token[0].endswith(":"):
      token = token[1:]
      if not token:
        continue

    op = token[0]
    if section == ".bss":
      if op != ".space":
        raise ValueError(".bss currently supports only .space")
      continue

    if op in DATA_SIZES:
      if section == ".text":
        raise ValueError(f"{op} in .text is not supported yet; use .data or .rodata")
      size = DATA_SIZES[op]
      for operand in token[1:]:
        value = symbols.get(operand)
        if not isinstance(value, int):
          try:
            value = int(operand, 0)
          except ValueError:
            if op not in (".word", ".dword"):
              raise ValueError(f"symbolic {op} is not supported: {operand}") from None
            kind = "R_RISCV_32" if size == 4 else "R_RISCV_64"
            add_relocation(program, operand, len(data[section]), kind, section=section)
            data[section].extend(bytes(size))
            continue
        value &= (1 << (size * 8)) - 1
        data[section].extend(value.to_bytes(size, "little"))
    elif op == ".space":
      if section == ".text":
        raise ValueError(".space in .text is not supported yet")
      data[section].extend(bytes(int(token[1], 0)))
    elif section == ".text":
      text_tokens.append(token)
    else:
      raise ValueError(f"Instruction outside .text: {op}")

  collect_pseudo_relocations(text_tokens, program)
  expanded = expand_relative_pseudos(text_tokens)
  instructions = parse(expanded, program)
  for instruction in encode(instructions, program):
    data[".text"].extend((instruction & 0xFFFFFFFF).to_bytes(4, "little"))
  return program

def resolve_value(value, symbols):
  if value in symbols:
    symbol = symbols[value]
    if isinstance(symbol, dict):
      return SECTION_BASES[symbol["section"]] + symbol["offset"]
    return symbol

  return int(value, 0)

def add_relocation(program, label, offset, relocation_type, section=".text"):
  if label not in program["symbols"]:
    program["symbols"][label] = {
      "section": None,
      "offset": 0
    }

  program["relocations"].append({
    "section": section,
    "offset": offset,
    "symbol": label,
    "type": relocation_type,
    "addend": 0
  })

def expand_relative_instruction(rd, operation):
  if operation == "la":
    return [
      ["auipc", rd, "0"],
      ["addi", rd, rd, "0"],
    ]

  if operation == "call":
    return [
      ["auipc", rd, "0"],
      ["jalr", rd, "0", rd]
    ]

def expand_relative_pseudos(tokens):
  expanded = []
  for token in tokens:
    if token[0] == "la":
      expanded.extend(expand_relative_instruction(token[1], "la"))
    elif token[0] == "call":
      expanded.extend(expand_relative_instruction("x1", "call"))
    else:
      expanded.append(token)
  return expanded

def collect_pseudo_relocations(tokens, program):
  # tokens contains only text instructions, with labels already removed.
  offset = 0
  for token in tokens:
    if token[0] == "la":
      label = token[2]
      add_relocation(program, label, offset, "R_RISCV_PCREL_HI20")
      lower_auipc = f".lower_auipc_{offset}"
      program["symbols"][lower_auipc] = {"section": ".text", "offset": offset}
      add_relocation(program, lower_auipc, offset + 4, "R_RISCV_PCREL_LO12_I")
      offset += 8
    elif token[0] == "call":
      add_relocation(program, token[1], offset, "R_RISCV_CALL_PLT")
      offset += 8
    else:
      offset += 4

def parse(tokens, program):
  instructions = []
  section_current = ".text"

  for token in tokens:
    # gnu style section definition
    if token[0] == ".section":
      section_current = token[1]
      continue

    # section change
    if len(token) == 1 and token[0] in SECTION_BASES:
      section_current = token[0]
      continue

    # definition / constant
    if len(token) == 3 and token[1] == "=":
      continue

    # labels within section
    if token[0].endswith(":"):
      token = token[1:]

      if not token:
        continue

    # data types
    if token[0] in [".word", ".half", ".byte", ".space"]:
      continue

    # pseudo-instructions
    if token[0] in ["la"]:
      continue 

    mnemonic = token[0]
    isa_data = instruction_table[mnemonic]
    instruction_type = isa_data["type"]

    if instruction_type == "R":
      instruction = {
        "type"    : "R",
        "mnemonic": mnemonic,
        "rd"      : register_number(token[1]),
        "rs1"     : register_number(token[2]),
        "rs2"     : register_number(token[3])
      }
    elif instruction_type == "I":
      if isa_data["I-type"] == "arithmetic":
       instruction = {
          "type"    : "I",
          "mnemonic": mnemonic,
          "rd"      : register_number(token[1]),
          "rs1"     : register_number(token[2]),
          "imm"     : resolve_value(token[3], program["symbols"])
        }
      elif isa_data["I-type"] == "offset":
        instruction = {
          "type"    : "I",
          "mnemonic": mnemonic,
          "rd"      : register_number(token[1]),
          "rs1"     : register_number(token[3]),
          "imm"     : resolve_value(token[2], program["symbols"])
        }
      elif isa_data["I-type"] == "system":
        instruction = {
          "type"    : "I",
          "mnemonic": mnemonic,
          "rd"      : 0,
          "rs1"     : 0,
          "imm"     : isa_data["imm"]
        }
    elif instruction_type == "S":
      instruction = {
        "type"    : "S",
        "mnemonic": mnemonic,
        "rs2"     : register_number(token[1]),
        "imm"     : resolve_value(token[2], program["symbols"]),
        "rs1"     : register_number(token[3])
      }
    elif instruction_type == "B":
      instruction = {
        "type"    : "B",
        "mnemonic": mnemonic,
        "rs1"     : register_number(token[1]),
        "rs2"     : register_number(token[2]),
        "label"   : program["symbols"][token[3]]["offset"]
      }
    elif instruction_type == "U":
      instruction = {
        "type"    : "U",
        "mnemonic": mnemonic,
        "rd"      : register_number(token[1]),
        "imm"     : resolve_value(token[2], program["symbols"])
      }
    elif instruction_type == "J":
      instruction = {
        "type"    : "J",
        "mnemonic": mnemonic,
        "rd"      : register_number(token[1]),
        "label"   : program["symbols"][token[2]]["offset"]
      }

    instructions.append(instruction)

  return instructions

def encode(instructions, program):
  machine_code = []
  pc = 0

  for instruction in instructions:
    isa_code = instruction_table[instruction["mnemonic"]]
    encoded_instruction = 0

    if instruction["type"] == "R":
      opcode  = isa_code["opcode"] 
      rd      = instruction["rd"]
      funct3  = isa_code["funct3"]
      rs1     = instruction["rs1"]
      rs2     = instruction["rs2"]
      funct7  = isa_code["funct7"]

      encoded_instruction = (
        opcode
        | (rd << 7)
        | (funct3 << 12)
        | (rs1 << 15)
        | (rs2 << 20)
        | (funct7 << 25)
      )
    elif instruction["type"] == "I":
      opcode  = isa_code["opcode"]
      rd      = instruction["rd"]
      funct3  = isa_code["funct3"]
      rs1     = instruction["rs1"]
      imm     = instruction["imm"]

      if instruction["mnemonic"] == "srai":
        imm |= 0b0100000 << 5

      encoded_instruction = (
        opcode
        | (rd << 7)
        | (funct3 << 12)
        | (rs1 << 15)
        | (imm << 20)
      )
    elif instruction["type"] == "S":
      opcode  = isa_code["opcode"]
      funct3  = isa_code["funct3"]
      rs1     = instruction["rs1"]
      rs2     = instruction["rs2"]
      imm     = instruction["imm"]
      
      imm_low  = imm        & 0x1F  # bits 4:0
      imm_high = (imm >> 5) & 0x7F  # bits 11:5

      encoded_instruction = (
        opcode
        | (imm_low << 7)
        | (funct3 << 12)
        | (rs1 << 15)
        | (rs2 << 20)
        | (imm_high << 25)
      )
    elif instruction["type"] == "B":
      opcode  = isa_code["opcode"]
      funct3  = isa_code["funct3"]
      rs1     = instruction["rs1"]
      rs2     = instruction["rs2"]
      label   = instruction["label"]
      
      imm = label - pc
      imm_12    = (imm >> 12) & 0x1   # bits 12
      imm_10_5  = (imm >> 5)  & 0x3F  # bits 10:5
      imm_4_1   = (imm >> 1)  & 0xF   # bits 4:1
      imm_11    = (imm >> 11) & 0x1   # bits 11

      encoded_instruction = (
        opcode
        | (imm_11 << 7)
        | (imm_4_1 << 8)
        | (funct3 << 12)
        | (rs1 << 15)
        | (rs2 << 20)
        | (imm_10_5 << 25)
        | (imm_12 << 31)
      )
    elif instruction["type"] == "U":
      opcode  = isa_code["opcode"]
      rd      = instruction["rd"]
      imm     = instruction["imm"]

      encoded_instruction = (
        opcode
        | (rd << 7)
        | (imm << 12)
      )
    elif instruction["type"] == "J":
      opcode  = isa_code["opcode"]
      rd      = instruction["rd"]
      label   = instruction["label"]

      imm = label - pc
      imm_20    = (imm >> 20) & 0x1   # bits 20
      imm_10_1  = (imm >> 1)  & 0x3FF # bits 10:1
      imm_11    = (imm >> 11) & 0x1   # bits 11
      imm_19_12 = (imm >> 12) & 0xFF  # bits 19:12

      encoded_instruction = (
        opcode
        | (rd << 7)
        | (imm_19_12 << 12)
        | (imm_11 << 20)
        | (imm_10_1 << 21)
        | (imm_20 << 31)
      )

    machine_code.append(encoded_instruction)
    pc += 4

  return machine_code

def write_file(output_filename, machine_code):
  with open(output_filename, "w") as file:
    for instruction in machine_code:
      file.write(f"{instruction & 0xFFFFFFFF:08x}\n")

def print_sections(program):
  print()
  for section in SECTION_BASES:
    data = program["section_data"].get(section, b"")
    size = program["section_size"][section]
    print(f"{section} ({size} bytes)")
    for offset in range(0, size + 1, 4):
      for symbol, symbol_data in program["symbols"].items():
        if isinstance(symbol_data, dict) and symbol_data["section"] == section and symbol_data["offset"] == offset:
          print(f"    {symbol}:")

      for relocation in program["relocations"]:
        if relocation["section"] == section and relocation["offset"] == offset:
          print(f"    <{relocation["type"]}>  {relocation["symbol"]:10}")

      if offset < len(data):
        print(f"  {offset:04x}:  {data[offset:offset + 4].hex(' ')}")

def main(input_filename, output_filename, debug=False):
  source = read_file(input_filename)
  tokens = expand_pseudo(tokenize(source))
  symbols, section_sizes = first_pass(tokens)
  program = assemble_sections(tokens, symbols, section_sizes)

  if debug:
    print_sections(program)

  text = program["section_data"][".text"]
  words = (int.from_bytes(text[i:i + 4], "little") for i in range(0, len(text), 4))
  write_file(output_filename, words)

if __name__ == "__main__":
  args = sys.argv[1:]
  debug_present = bool(args and args[0] in ("DEBUG=0", "DEBUG=1"))
  debug_state = bool(args and args[0] == "DEBUG=1")
  if debug_present:
    args = args[1:]
  if len(args) != 2:
    sys.exit("Usage: python3 assembler.py [DEBUG=0|DEBUG=1] input.s output.hex")
  main(args[0], args[1], debug_state)
