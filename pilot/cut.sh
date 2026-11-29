#!/bin/sh
# cut.sh in.wav out.m4a start end : trim with small padding, normalise loudness, AAC mono 64k
ffmpeg -hide_banner -loglevel error -y -i "$1" -ss "$3" -to "$4" -af "loudnorm=I=-18:TP=-2:LRA=11,afade=t=in:d=0.04,areverse,afade=t=in:d=0.08,areverse" -ac 1 -ar 44100 -c:a libmp3lame -b:a 64k "$2"
