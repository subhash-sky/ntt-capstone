// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/06/rect/Rect.asm

// Draws a filled rectangle at the top-left corner of the screen.
// The rectangle is 16 pixels wide and R0 pixels tall.

   @R0
   D=M
   @INFINITE_LOOP
   D;JLE          // if R0 <= 0 goto INFINITE_LOOP
   @counter
   M=D            // counter = R0
   @SCREEN
   D=A
   @address
   M=D            // address = 16384 (base address of the Hack screen)
(LOOP)
   @address
   A=M
   M=-1           // RAM[address] = 1111111111111111 (all pixels black)
   @address
   D=M
   @32
   D=D+A
   @address
   M=D            // address = address + 32
   @counter
   MD=M-1         // counter--
   @LOOP
   D;JGT          // if counter > 0 goto LOOP
(INFINITE_LOOP)
   @INFINITE_LOOP
   0;JMP
