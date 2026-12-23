      * SPDX-License-Identifier: MIT
      * POPCORN -- the till of a popcorn stand, on a short day.
      * corn's own example: every command on the site runs on it.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. POPCORN.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-SALE.
           05  WS-SIZE             PIC X(6).
           05  WS-BOXES            PIC 9(3).
           05  WS-PRICE            PIC 9(2)V99.
           05  WS-AMOUNT           PIC S9(5)V99 COMP-3.
       01  WS-TILL                 PIC S9(5)V99 VALUE 0.
       01  WS-SHOW                 PIC Z(5)9.99.

       PROCEDURE DIVISION.
       MAIN-LOGIC.
           MOVE "SMALL" TO WS-SIZE
           MOVE 12 TO WS-BOXES
           PERFORM RING-UP
           MOVE "LARGE" TO WS-SIZE
           MOVE 10 TO WS-BOXES
           PERFORM RING-UP
           PERFORM REFUND-ONE-BOX
           MOVE WS-TILL TO WS-SHOW
           DISPLAY "IN THE TILL: " WS-SHOW
           STOP RUN.

       RING-UP.
           PERFORM FIND-PRICE
           COMPUTE WS-AMOUNT = WS-BOXES * WS-PRICE
      *    Ten boxes or more: 10 percent off.
           IF WS-BOXES >= 10
               COMPUTE WS-AMOUNT = WS-AMOUNT * 0.9
           END-IF
           ADD WS-AMOUNT TO WS-TILL.

       FIND-PRICE.
           EVALUATE WS-SIZE
               WHEN "SMALL"
                   MOVE 2.50 TO WS-PRICE
               WHEN "LARGE"
                   MOVE 4.00 TO WS-PRICE
               WHEN OTHER
                   MOVE 0 TO WS-PRICE
           END-EVALUATE.

       REFUND-ONE-BOX.
           PERFORM FIND-PRICE
           SUBTRACT WS-PRICE FROM WS-TILL.
