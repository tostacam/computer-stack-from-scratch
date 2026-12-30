.text
_start:
  la x1, counter
  lw x2, 0(x1)

loop:
  j loop

.data
counter:
  .word 42

.section .rodata
message:
  .word 123

.bss
buffer:
  .space 16
