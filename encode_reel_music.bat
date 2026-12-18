ffmpeg -y -framerate 24 -i frames\f_%%04d.png -i score_norm.wav -c:v libx264 -pix_fmt yuv420p -crf 17 -preset slow -c:a aac -b:a 256k -shortest -movflags +faststart by_aayush_reel_v3.mp4
