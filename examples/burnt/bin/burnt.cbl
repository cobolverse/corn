      * SPDX-License-Identifier: MIT
      * BURNT -- deliberately wrong. It compiles without a warning, and
      * corn lint finds what is wrong with it.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. BURNT.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-CARD.
           05  WS-CARD-TEXT        PIC X(6).
           05  WS-CARD-COUNT REDEFINES WS-CARD-TEXT
                                   PIC 9(6).
       01  WS-TOTAL                PIC 9(7) VALUE 0.
       01  WS-OLD-TOTAL            PIC 9(7) VALUE 0.

       PROCEDURE DIVISION.
       MAIN-LOGIC.
           MOVE "BUTTER" TO WS-CARD-TEXT
           ADD WS-CARD-COUNT TO WS-TOTAL
           DISPLAY "KERNELS: " WS-TOTAL
           STOP RUN.
