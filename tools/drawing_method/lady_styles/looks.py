"""Six looks for the Lady, each on the same two boards of the opening (story: six boards, one look), in plain words. Only words go to the
generator: no start picture, and no names of anybody's characters or artists.

Board 1, her shadow: too long, sliding up the vine rows to our door. Board 4, her face: much too close, and it decides the look. Every look
gets the same scenes, word for word, so that they can be compared. Only "she is the sky" has her face in its own way.

Two lengths. PixelLab doesn't say how much of a long text its models follow, so the plain generator gets about 75 words, and the pro one,
which is made for bigger pictures, 110 to 150. What matters most always comes first: the look, then what fills the picture, then her eyes.
"""
WHO = "a woman of about fifty, dark brown skin, long straight black hair parted in the middle"
SHADOW = dict(
    plain="A neglected vineyard at dusk, seen from a doorstep. Down the lane between the vine rows lies a woman's enormously long black shadow, long hair and long gown, its head reaching the "
          "bottom edge. Leaves blow sideways; the shadow is sharp and still. Far off at the end of the lane, one tiny gleam of gold.",
    pro="A neglected vineyard at dusk, seen from a doorstep, looking down the lane between two crooked rows of grapevines. The shadow of a tall woman lies the whole length of the lane, far longer "
        "than any shadow should be: long straight hair, narrow shoulders, long gown. Its head touches the doorstep at the bottom edge. Leaves and dry grass blow hard to one side, but the shadow is "
        "sharp and perfectly still. She is only a small upright gleam of gold at the far end.")
GAZE = dict(
    plain="Very large dark eyes look straight into ours with endless tender love. Small closed smile. Serene, ancient, far too still, frightening.",
    pro="Her very dark eyes, a little too large, catch the light and look straight into ours with complete and tender love, as if she always knew we would come. A small "
        "closed smile. Serene, ancient, otherworldly, perfectly still, and frightening because she loves us so much.")
FACE = dict(
    plain=(f"Extreme close-up, a face filling the whole picture, straight on, symmetrical: {WHO}. {{gaze}} Last gold light, darkness behind.",
           f"Extreme close-up, a face leaning in from the dark, tilted tenderly, half lit gold and half black shadow with one eye shining in it: {WHO}. {{gaze}}"),
    pro=(f"Much too close: one face fills the whole picture from edge to edge, straight on, exactly symmetrical: {WHO}. {{gaze}} Last gold light on her skin, darkness behind her.",
         f"Much too close: one face leans in to us from the dark, tilted tenderly, as one bends over a sleeping child: {WHO}. Half of it is lit gold, half is lost in shadow, with one eye shining there. {{gaze}}"))
SKY_FACE = dict(
    plain=(f"One immense face fills the evening sky, looking down at us: {WHO}. Her hair becomes the starry night. Tiny at the bottom edge, a dark vineyard and a house with one lit window. {{gaze}}",
           f"Evening clouds have become one immense face, tilted tenderly, half lit by the last sun and half night, bending close over a toy-sized vineyard: {WHO}. {{gaze}}"),
    pro=(f"One immense face fills the whole evening sky, looking down at us: {WHO}. Her hair pours down both sides and becomes the night, with the first stars in it. Far below, very small at the bottom "
         f"edge, lie the dark rows of a vineyard and a tiny house with one lit window. {{gaze}}",
         f"Evening clouds over low hills have become one immense face, bending down close over a vineyard as small as a toy, tilted tenderly, as one bends over a sleeping child: {WHO}. Half of it is lit by "
         f"the last sun and half is already night, with one eye shining there. {{gaze}}"))
END = dict(plain="No text.", pro="One complete scene filling the whole tall picture. No lettering, no speech balloons.")
SCENES = ("board1-shadow", "board4-face-a", "board4-face-b")
STYLE = {  # name: (what Rafe was told it is, short, long)
 "1-night-comic": ("Night comic", "Dark night-time crime comic, almost all solid black ink, hard shadows, slashes of cold blue, one warm gold edge light.",
   "Detailed pixel art in the manner of a dark night-time crime comic: almost the whole picture is solid black ink, hard-edged shadow, a few slashes of cold blue light and one warm gold edge light. No soft shading."),
 "2-old-strip": ("Old phantom strip", "1930s newspaper adventure strip, flat bold colors, printed dots, black brush lines, purple night, yellowed paper.",
   "Pixel art in the manner of a 1930s newspaper adventure strip: flat bold printed colors a little out of register, coarse printed dots, confident black brush lines, deep purple night, yellowed newsprint."),
 "3-she-is-the-sky": ("She is the sky", "Enormous quiet twilight in deep plum, ember and gold, broad calm shapes, dreamlike.",
   "Detailed pixel art of an enormous, quiet twilight: deep plum, ember and gold, painted in broad calm shapes, dreamlike scale."),
 "4-temple-icon": ("Temple icon", "Ancient temple panel painting, cracked flaking gold leaf, flat shapes, dark red and black, bare old wood.",
   "Detailed pixel art of an ancient temple panel painting: cracked and flaking gold leaf, flat shapes without perspective, dark red and black pigment, candle soot, bare old wood showing through."),
 "5-ghost-photograph": ("Ghost photograph", "Very old faded photograph, brown and cream, scratches, double exposure with vine rows showing through everything, a trace of gold.",
   "Detailed pixel art of a very old faded photograph: brown and cream tones, scratches, fogged edges, a long double exposure in which rows of grapevines show through everything. Only gold has kept a trace of color."),
 "6-woodcut": ("Woodcut", "Rough old woodcut print, harsh black ink on bare paper, carved gouge marks, one flat color, gold.",
   "Pixel art in the manner of a rough old woodcut print: harsh black ink on bare paper, carved gouge marks, splintered lines, and one single flat color, gold, used only for her."),
}
def told(kind, name):
    """the three texts for one look"""
    say, short, long_ = STYLE[name]; faces = (SKY_FACE if name.startswith("3") else FACE)[kind]
    return [f"{dict(plain=short, pro=long_)[kind]} {s} {END[kind]}" for s in (SHADOW[kind], *(f.format(gaze=GAZE[kind]) for f in faces))]
LOOKS = {n: (STYLE[n][0], {k: told(k, n) for k in ("plain", "pro")}) for n in STYLE}
