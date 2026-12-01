// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/06/pong/Pong.asm
//
// Pong game — simplified version for assembler testing.
// Moves a paddle on screen based on keyboard input (KBD).
// Uses: R0 (ball x), R1 (ball y), R2 (paddle position).

// ----- Initialization -----
   @SCREEN
   D=A
   @R2
   M=D            // paddle starts at top of screen

// ----- Main game loop -----
(MAIN_LOOP)
   @KBD
   D=M            // read keyboard

   @MOVE_UP
   D;JEQ          // if no key pressed, treat as move up

   @130
   D=D-A          // 130 = up arrow key code
   @MOVE_UP
   D;JEQ

   @131
   D=D-A          // difference from 131 (down arrow)
   @MOVE_DOWN
   D;JEQ

   @MAIN_LOOP
   0;JMP

// ----- Move paddle up -----
(MOVE_UP)
   @R2
   D=M
   @SCREEN
   D=D-A
   @MAIN_LOOP
   D;JLE          // already at top, don't move further up
   @R2
   M=M-1          // paddle position - 1
   @DRAW
   0;JMP

// ----- Move paddle down -----
(MOVE_DOWN)
   @8160           // bottom limit (screen end - paddle height)
   D=A
   @R2
   D=D-M
   @MAIN_LOOP
   D;JLE          // already at bottom
   @R2
   M=M+1          // paddle position + 1
   @DRAW
   0;JMP

// ----- Draw paddle -----
(DRAW)
   @R2
   A=M
   M=-1           // draw top word of paddle
   @R2
   D=M
   @32
   A=D+A
   M=-1           // draw second row of paddle
   @MAIN_LOOP
   0;JMP
