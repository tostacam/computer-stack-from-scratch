.text
_start:
  la x1, counter
  lw x2, 0(x1)

loop:
  j loop
  call uart_write

.data
counter:
  .half 42
extra_var:
  .word 32

.section .rodata
message:
  .word 123

.bss
buffer:
  .space 16
