"""Burns word-by-word captions on the frames and makes the video.  python captions.py FRAMEDIR OUT.mp4"""
import sys, subprocess, tempfile, os
LINES = [(14,32,"REN? REN!"),(38,78,"MY HAND'S DOING THE THING!"),(86,112,"WHAT THING?"),(122,168,"YOU DREW ON IT AGAIN?"),
         (188,214,"IT'S THE MARK!"),(242,300,"NO. NO NO NO. WASH IT OFF.")]
ts = lambda f: "0:00:%05.2f" % ((f-1)/30)
ass = ["[Script Info]","PlayResX: 720","PlayResY: 1280","[V4+ Styles]",
 "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, Bold, Outline, Shadow, Alignment, MarginV",
 "Style: a,DejaVu Sans,68,&H00FFFFFF,&H00101010,1,6,2,8,170","[Events]","Format: Layer, Start, End, Style, Text"]
for start,end,text in LINES:
    words = text.split(); total = sum(len(w)+2 for w in words); f = start
    for i,w in enumerate(words):
        g = end if i == len(words)-1 else f+(end-start)*(len(w)+2)/total
        col = "{\\c&H5CE8FF&}" if start in (14,38,188) else ""
        ass.append("Dialogue: 0,%s,%s,a,{\\fscx80\\fscy80\\t(0,80,\\fscx100\\fscy100)}%s%s" % (ts(f),ts(g),col,w)); f = g
path = os.path.join(tempfile.mkdtemp(), "c.ass"); open(path,"w").write("\n".join(ass))
subprocess.run(["ffmpeg","-v","error","-y","-framerate","30","-i",os.path.join(sys.argv[1],"f%04d.png"),
    "-vf",f"scale=720:1280:flags=lanczos,ass={path}","-c:v","libx264","-crf","19","-pix_fmt","yuv420p",sys.argv[2]], check=True)
