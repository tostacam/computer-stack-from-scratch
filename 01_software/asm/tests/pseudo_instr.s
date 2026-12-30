_start:
  # li  - small values
  li x1, 42
  li x2, 2047
  li x3, 2048
  li x4, 4095
  li x5, -1
  li x6, -2049

  # li - bigger values
  li x7, 0x20000000
  li x8, 0x20000004
  li x9, 0x20000010

  # la
  la x10, target

  # j
  j target

target:
  li x11, 123

  # call
  call function

done: 
  j done

function: 
  addi x12, x0, 7
  ret               # ret
   
