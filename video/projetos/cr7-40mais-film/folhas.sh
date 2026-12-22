#!/bin/bash
# folhas de contato: bash folhas.sh <pasta de saída>
timeout 90 node quadros.cjs 0.2,0.5,1.1,2.2,3.0,3.5,3.72,4.1,4.3,4.8,5.12,5.6 $1/q1.jpg &
timeout 90 node quadros.cjs 5.94,6.12,6.5,7.6,8.4,9.1,9.5,10.4,11.9,12.8,13.5,13.85 $1/q2.jpg &
timeout 90 node quadros.cjs 14.1,14.6,15.2,16.4,17.5,17.9,18.3,19.1,19.7,19.95,20.9,21.05 $1/q3.jpg &
timeout 90 node quadros.cjs 21.5,22.15,22.7,23.3,24.1,25.2,25.6,26.5,27.2,27.45,28.4,28.7 $1/q4.jpg &
timeout 90 node quadros.cjs 29.0,29.5,29.95,30.03,30.12,30.3,30.9,33.2 $1/q5.jpg & wait
