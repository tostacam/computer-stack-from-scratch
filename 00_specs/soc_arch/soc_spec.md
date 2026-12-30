# SOC Architecture Spec

## 0. SOC Datapath

<img src="datapath_soc.png" alt="SOC diagram" width="30%">

---

## 1. Architecture

| Component | Specification |
|----------|---------------|
| ISA | RISC-V (inspired) |
| Data Width | 64-bit |
| Address Width | 32-bit |
| RAM | 64KB |
| ROM | 64KB |
| Registers | 32 × 64-bit |
| Program Counter | 64-bit |
| ALU | 64-bit |
| Clock | Single-cycle |
| Endianness | Little-endian |

## 2. Memory Map

The system uses a simple memory-mapped architecture where all peripherals are accessed through the CPU's address space.

| Address Range | Size | Device |
|---------------|------|--------|
| `0x00000000` - `0x0000FFFF` | 64 kB | Boot ROM |
| `0x00010000` - `0x0001FFFF` | 64 kB | RAM |
| `0x00020000` - `0x00021000` | 4 kB | Testing ONLY |
| `0x20000000` | 4 B | GPIO Output |
| `0x20000004` | 4 B | GPIO Input |
| `0x20000008` | 4 B | GPIO Output Enable |
| `0x20000010` | 4 B | UART TX data |
| `0x20000014` | 4 B | UART RX data |
| `0x20000018` | 1 B (0, 1 bit) | UART Status |

#### Notes
- The CPU has a **32-bit address space**, but only a small portion is currently used.
- Boot execution begins at **`0x00000000`**.
- Peripherals are **memory-mapped**, meaning they are accessed with normal `lw`/`sw` instructions.
- Additional devices (timers, interrupts, SPI, etc.) can be added later.

## 3. Program's Address Space

<img src="program_address_space.png" alt="Program Address Space" width="30%">
