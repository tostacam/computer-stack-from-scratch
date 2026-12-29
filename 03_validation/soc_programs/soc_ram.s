# Test RAM only operations
_start:
  lui  x1, 0x10       # RAM_BASE_ADDR
  addi x2, x0, 42
  addi x3, x0, 165
  sw   x2, 0(x1)
  sw   x3, 4(x1)
  lw   x4, 0(x1)
  bne  x4, x2, fail
  lw   x4, 4(x1)
  bne  x4, x3, fail
  sb   x3, 8(x1)
  lbu  x4, 8(x1)
  bne  x4, x3, fail
  jal  x0, pass

pass:
  lui  x10, 0x20      # TEST_BASE_ADDR
  addi x11, x0, 1     # 1 = PASS
  sw   x11, 0(x10)
  jal  x0, done

fail:
  lui  x10, 0x20      # TEST_BASE_ADDR
  addi x11, x0, 2     # 2 = FAIL
  sw   x11, 0(x10)
  jal  x0, done

done:
  jal  x0, done
