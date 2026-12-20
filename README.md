# by Aayush

A 27-second vertical reel (1080x1920, 24 fps) built in Blender 5.3 / Cycles.

A calculator comes apart and becomes a robot. A crochet muffler becomes part of its frame. The core powers on at sunrise, and a mechanical hand takes the glowing core. Ends on "Aayush — by Aayush", then AAYUSHIFTY.

- `by_aayush_reel_v4.mp4`: final reel with score (Christmas edition: Santa cap, lights, tree, snow, armoured robot with red visor)
- `by_aayush.blend`: full scene (textures packed)
- `score_norm.wav`: original procedural score (`tools/score.py`, numpy + scipy), normalized to -14 LUFS
- `tools/`: Blender build/inspect scripts (muffler wrap, placement search, check renders)
- `encode_reel_music.bat`: ffmpeg encode of `frames/` + score

Render: `blender -b by_aayush.blend -a` writes `frames/f_####.png`, then run `encode_reel_music.bat`.

Assets: Poly Haven (CC0) wood table and industrial pipe lamp. Robot mesh generated locally with Hunyuan3D-2mini.
