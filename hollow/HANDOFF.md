# HOLLOW: where we are

Short blocky-style 3D videos (about 2 min, vertical) made with Blender scripts. Original story, names and designs only.

## Story, Part 1
A black tower appears at 3:00 AM; only chosen people enter. Ren (18, delivery rider, not chosen) grabs his sister Sia (10) and forces his way in. The tower counts one player too many and hunts the extra. Whatever fails to kill Ren leaves its shadow behind and obeys him.

Voices: Ren quick and dry; Sia bright, then shaky; Dax (20s) loud and cocky; the Tower calm, deep, slow.

Beats: cold open (Ren on his knees) 0:00; kitchen, Sia's mark glows 0:10; tower slams down, Ren grabs on 0:28; Dax vs "pizza boy" 0:42; "Players permitted: thirty. Present: thirty-one." 1:00; the Warden attacks 1:12; cornered 1:32; shadow arm catches the blade 1:40; "Floor one will not open until the extra player is dead." 1:50.

## Requirements
- Fluid, not stiff: bendable joints, easing, follow-through, live faces, camera work.
- Fast, natural dialogue (about 2.5 to 3 words a second).
- Voices with Chatterbox (`chatterbox-tts`, separate Python environment), no cloning real people without permission.
- No copyrighted music, assets or characters.

## Done
- `kitchen.py`: 10 s kitchen test (300 frames, 30 fps). Stills checked; full render stopped at 51 frames. No voices yet.
- `captions.py`: burns captions and encodes the video (needs ffmpeg).

## Run
    pip install bpy        # in a separate environment
    python kitchen.py frames --scale 1.0 --samples 24
    python captions.py frames test.mp4
The script renders on CPU (`C.device="CPU"`); switch to GPU on a PC with one.
