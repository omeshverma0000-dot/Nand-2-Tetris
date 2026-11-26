// Box.asm  (Capstone Part C)
// K = 31  ->  top row = 31, 20 rows tall,
//                         width = 16 * ((31 mod 4) + 1) = 64 pixels = 4 words
//
// *** the two numbers that depend on K: 992 and 4 ***
//   @992  = 32 * K                      (first word of row K)
//   @4    = (K mod 4) + 1               (words per row; 1 word = 16 pixels)

(LOOP)                      // ---- check keyboard, choose colour ----
    @KBD
    D=M
    @BLACK
    D;JNE                   // key pressed -> black
    @color
    M=0                     // no key -> white (box disappears)
    @DRAW
    0;JMP
(BLACK)
    @color
    M=-1                    // -1 = 1111111111111111 = 16 black pixels

(DRAW)                      // ---- draw the box in that colour ----
    @992                    // 32*K = 32*31
    D=A
    @SCREEN
    D=D+A
    @addr
    M=D                     // addr = first word of the top row
    @20
    D=A
    @rows
    M=D                     // 20 rows to draw

(ROWLOOP)
    @rows
    D=M
    @LOOP
    D;JEQ                   // all rows drawn -> check key again

    @addr
    D=M
    @ptr
    M=D                     // ptr = start of this row
    @4                      // (K mod 4)+1 = 4 words
    D=A
    @cols
    M=D                     // words left in this row

(COLLOOP)
    @color
    D=M
    @ptr
    A=M
    M=D                     // paint 16 pixels
    @ptr
    M=M+1                   // next word
    @cols
    MD=M-1
    @COLLOOP
    D;JGT                   // more words in this row?

    @32
    D=A
    @addr
    M=D+M                   // addr += 32  (next screen row)
    @rows
    M=M-1
    @ROWLOOP
    0;JMP
