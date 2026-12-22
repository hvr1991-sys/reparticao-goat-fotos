#!/bin/bash
# folhas de contato: bash folhas.sh <pasta de saída>
timeout 90 node quadros.cjs 0.15,0.6,1.3,2.5,3.6,4.3,5.2,6.1,6.9,8.4,9.6,10.4,11.6,13.4 $1/q1.jpg &
timeout 90 node quadros.cjs 14.8,15.3,16.6,17.5,18.6,19.6,20.7,21.3,21.6,22.4,23.6,24.4,24.72,25.6 $1/q2.jpg &
timeout 90 node quadros.cjs 26.6,27.6,28.6,29.2,29.75,30.8,33 $1/q3.jpg & wait
