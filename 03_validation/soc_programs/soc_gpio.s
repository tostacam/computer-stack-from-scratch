# Test GPIO input/output (mostly memory address test)
_start:
  lui  x1, 0x20000      # GPIO_BASE_ADDR (output)
  addi x2, x0, 255
  sw   x2, 8(x1)        # GPIO_BASE_ADDR + 8 (input)
  addi x3, x0, 165
  sw   x3, 0(x1)
  lw   x4, 8(x1)        # GPIO_BASE_ADDR + 8 (input)
  bne  x4, x2, fail
  lw   x4, 0(x1)        # GPIO_BASE_ADDR (output)
  bne  x4, x3, fail
  jal  x0, pass

pass:
  lui  x10, 0x20
  addi x11, x0, 1
  sw   x11, 0(x10)
done:
  jal  x0, done

fail:
  lui  x10, 0x20
  addi x11, x0, 2
  sw   x11, 0(x10)
failed:
  jal  x0, failed
