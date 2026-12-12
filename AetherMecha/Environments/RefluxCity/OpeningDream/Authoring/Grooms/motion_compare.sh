#!/bin/bash
set -eu
root=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream
a="$root/CinematicFinish/AetherMecha_Opening_Dream.mp4"
b="$root/GroomEdition/AetherMecha_Opening_Dream.mp4"
ffmpeg -y -loglevel error -filter_complex_threads 4 -ss 14.5 -t 4 -i "$a" -ss 14.5 -t 4 -i "$b" -ss 77 -t 4 -i "$a" -ss 77 -t 4 -i "$b" -filter_complex "[0:v]scale=960:402[l0];[1:v]scale=960:402[r0];[2:v]scale=960:402[l1];[3:v]scale=960:402[r1];[l0][r0]hstack=2[v0];[l1][r1]hstack=2[v1];[v0][v1]concat=n=2:v=1:a=0,pad=1920:450:0:48:color=0x15191d,drawtext=font=DejaVu\ Sans:text='Original film':x=24:y=11:fontsize=23:fontcolor=white,drawtext=font=DejaVu\ Sans:text='Strand groom':x=984:y=11:fontsize=23:fontcolor=white[v];[1:a]afade=t=out:st=3.92:d=0.08[a0];[3:a]afade=t=in:d=0.08[a1];[a0][a1]concat=n=2:v=0:a=1[a]" -map '[v]' -map '[a]' -c:v libx264 -threads 6 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart "$root/GroomEdition/Jay_and_Lhaeira_in_Motion.mp4"
