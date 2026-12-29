# Test UART transmission
_start:
  lui  x1, 0x20000        # GPIO_BASE_ADDR
  addi x2, x0, 65         # ASCII[65] = 'A'
  sw   x2, 16(x1)         # UART_BASE_ADDR
  lui  x3, 0x3            # random delay
wait_tx:
  addi x3, x3, -1
  bne  x3, x0, wait_tx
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
