# Quick test for GPIO/RAM check, shouldn't overwrite each other
_start:
  lui  x1, 0x10         # RAM_BASE_ADDR
  lui  x2, 0x20000      # GPIO_BASE_ADDR
  addi x3, x0, 42
  addi x4, x0, 165
  sw   x3, 0(x1)
  sw   x4, 0(x2)
  lw   x5, 0(x1)
  bne  x5, x3, fail
  lw   x5, 0(x2)
  bne  x5, x4, fail
  jal  x0, pass

pass:
  lui  x10, 0x20        # TEST_BASE_ADDR
  addi x11, x0, 1       # 1 = PASS
  sw   x11, 0(x10)
  jal  x0, done

fail:
  lui  x10, 0x20        # TEST_BASE_ADDR
  addi x11, x0, 2       # 2 = FAIL
  sw   x11, 0(x10)
  jal  x0, done

done:
  jal  x0, done
