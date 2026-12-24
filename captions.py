"""Write the step captions on the video frames and make pics/assembly.mp4 (needs pillow and ffmpeg)."""
import json, glob, os, subprocess
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.abspath(__file__)); caps = json.load(open(R+'/out/captions.json'))
font = ImageFont.truetype(next(p for p in ('/System/Library/Fonts/Helvetica.ttc', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(p)), 29)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1280x788', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', R+'/pics/assembly.mp4'], stdin=subprocess.PIPE)
for q in sorted(glob.glob(R+'/out/frames/f_*.png')):
    n = int(q[-8:-4]); t = [c for f, c in caps if f <= n][-1]; im = Image.new('RGB', (1280, 788), (20, 28, 42)); im.paste(Image.open(q).convert('RGB').resize((1280, 720)), (0, 0)); d = ImageDraw.Draw(im); w = d.textlength(t, font=font); assert w < 1260, t
    d.text((640-w/2, 736), t, font=font, fill='white'); p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
