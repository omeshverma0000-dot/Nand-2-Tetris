# Nand to Tetris Capstone – Make the Computer Draw a Box

Name: ____________   Roll no: ____________   **K = 31**
Box: starts at row K, 20 rows tall, 16 x ((K mod 4)+1) pixels wide.

capstone/
  partA_computer/   CPU.hdl  Memory.hdl  Computer.hdl
  partB_assembler/  assembler.py  compare.py  tests/  output/
  partC_box/        Box.asm  Box.hack
  screenshots/      (test screenshots + box screenshot for the report)

Run assembler:   python assembler.py tests/Add.asm output/Add.hack
Compare:         python compare.py output/Add.hack official/Add.hack
Make Box.hack:   python assembler.py ../partC_box/Box.asm ../partC_box/Box.hack
