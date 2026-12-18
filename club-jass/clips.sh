#!/bin/sh
# Extrait les passages des deux vidéos fournies : sh clips.sh video_tirelire.mp4 video_bocal.mp4
A="$1"; B="$2"
clip(){ mkdir -p clips/$1; ffmpeg -v error -y -ss $3 -i "$2" -t $4 -vf "fps=30,scale=720:1280" -q:v 4 clips/$1/%03d.jpg
  ffmpeg -v error -y -ss $3 -i "$2" -t $4 -vf "scale=540:960" -an -c:v libx264 -crf 28 -preset veryfast -movflags +faststart clips/$1.mp4; }
clip c1 "$A" 0.2 3.6; clip c2 "$B" 2.0 4.0; clip c4 "$B" 18.0 4.5; clip c5 "$B" 10.5 3.0
