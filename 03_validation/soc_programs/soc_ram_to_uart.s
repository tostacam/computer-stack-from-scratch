# Test byte transfer from RAM to UART
_start:
  lui  x1, 0x10           # RAM_BASE_ADDR
  addi x2, x0, 66         # ASCII[66] = 'B'
  sb   x2, 0(x1)
  lbu  x3, 0(x1)
  bne  x3, x2, fail
  lui  x4, 0x20000        # GPIO_BASE_ADDR
  sw   x3, 16(x4)         # UART_BASE_ADDR
  lui  x5, 0x3            # lowkey random delay amount
wait_tx:
  addi x5, x5, -1
  bne  x5, x0, wait_tx
  jal  x0, pass

pass:
  lui  x10, 0x20          # TEST_BASE_ADDR
  addi x11, x0, 1         # 1 = PASS
  sw   x11, 0(x10)
  jal  x0, done

fail:
  lui  x10, 0x20          # TEST_BASE_ADDR
  addi x11, x0, 2         # 2 = FAIL
  sw   x11, 0(x10)
  jal  x0, done

done:
  jal  x0, done
