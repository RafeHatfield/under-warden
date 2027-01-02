"""Six looks for the Lady, in plain words. Only words go to the generator: no start picture, no names of anybody's characters or artists.

Every picture is: its LOOK, then its scene, then HER (or what of her is seen), then GAZE, then PLAIN.
Two scenes each, so that one look gets two different compositions. The night comic is three panels, each a picture of its own.
"""
HER = "She is a tall woman of about fifty with dark brown skin, long straight black hair parted in the middle, and a plain long gold gown closed at the throat."
GAZE = ("She looks straight at us with complete and tender love and a small closed smile, as if she has waited years for us and always knew we would come. Her eyes are a "
        "little too large, very dark, and catch the light. She is far too still. Serene, ancient, otherworldly, and frightening because she loves us so much.")
PLAIN = "One complete scene filling the whole tall picture. No lettering, no speech balloons, no signature."

NIGHT = ("Detailed pixel art in the manner of a dark night-time crime comic: almost the whole picture is solid black ink, hard-edged shadow, a few thin slashes of cold blue "
         "moonlight and one warm gold edge light. Extreme contrast, no grey, no soft shading.")
STRIP = ("Pixel art in the manner of a 1930s newspaper adventure strip: flat bold printed colors a little out of register, coarse printed dots, confident black brush lines, "
         "deep purple night, yellowed newsprint showing through.")
SKY = "Detailed pixel art of an enormous, quiet twilight: deep plum, ember and gold, painted in broad calm shapes, dreamlike scale."
ICON = ("Detailed pixel art of an ancient temple panel painting: cracked and flaking gold leaf, flat figures without perspective, dark red and black pigment, candle soot, "
        "bare old wood showing through.")
PHOTO = "Detailed pixel art of a very old faded photograph: brown and cream tones, scratches, fogged edges, a long double exposure."
CUT = ("Pixel art in the manner of a rough old woodcut print: harsh black ink on bare paper, carved gouge marks, splintered lines, and one single flat color, gold, used "
       "only for her.")

LOOKS = {  # name: (what Rafe was told it is, [scene, scene])
 "1a-night-vineyard": ("Night comic, panel 1: the vineyard", [
   f"{NIGHT} A wide view from high up: long crooked rows of neglected grapevines run away to a black horizon, every leaf only an edge of blue light. Far down the middle row stands "
   f"one tiny upright woman in gold, the only warm thing in the picture, and her shadow reaches from her all the way to the bottom edge. {PLAIN}",
   f"{NIGHT} A view from low between two rows of grapevines: black twisted trunks and posts stand on both sides like bars, wind-torn leaves against a thin strip of night sky. At the "
   f"far end of the row a tall woman stands perfectly still, all black but for one gold line down her edge. {PLAIN}"]),
 "1b-night-outline": ("Night comic, panel 2: her outline", [
   f"{NIGHT} A tall woman stands among black grapevines in front of a huge low moon. She is one solid black shape with long straight hair and a long gown. Only a gold line down her "
   f"edges is lit, and her two calm eyes, looking straight at us. {PLAIN}",
   f"{NIGHT} Seen from low down and close, from the waist up, a tall woman with long straight hair bends her head a little toward us, tenderly. Her face is lost in black but for two "
   f"bright calm eyes and the curve of a small loving smile. A gold line runs down her hair and shoulder. Black vine leaves crowd the edges. {PLAIN}"]),
 "1c-night-eyes": ("Night comic, panel 3: very close on her eyes", [
   f"{NIGHT} An extreme close-up: a woman's two eyes and the bridge of her nose, dark brown skin, in one narrow band of gold light across the middle of the picture. Everything above "
   f"and below is solid black. Her eyes are wide, dark, calm and full of love, and tiny rows of vines are reflected in them. She looks straight at us and doesn't blink. {PLAIN}",
   f"{NIGHT} An extreme close-up of half a woman's face, filling the picture, dark brown skin lit gold. The other half is solid black. One large dark eye, calm and adoring, looks "
   f"straight at us, above the corner of a small tender smile. {PLAIN}"]),
 "2-old-strip": ("Old phantom strip", [
   f"{STRIP} A neglected vineyard at night under an enormous yellow moon. In the middle of the vines she stands full length, one open hand held out to us. {HER} {GAZE} {PLAIN}",
   f"{STRIP} She is seen close, from the chest up, in front of a purple night sky with a great yellow moon behind her, black and green vine leaves crowding in from every edge. {HER} {GAZE} {PLAIN}"]),
 "3-she-is-the-sky": ("She is the sky", [
   f"{SKY} A woman's face fills the entire sunset sky, looking down at us. Her long black hair pours down both sides and turns into the night, with the first stars in it, and the "
   f"low sun glows at her throat. Far below her, very small, lie the dark rows of a vineyard and a tiny house with one lit window. Dark brown skin, lit gold. {GAZE} {PLAIN}",
   f"{SKY} Evening clouds over low hills have become an immense woman bending over the land, half cloud and half woman, dark brown face, long black hair streaming into night, her gold "
   f"gown falling to the ground as the last sunlight. Below her a vineyard, as small as a toy. {GAZE} {PLAIN}"]),
 "4-temple-icon": ("Temple icon", [
   f"{ICON} A goddess stands full length, facing us, perfectly symmetrical, far larger than everything round her, a plain worn gold disc behind her head, rows of tiny vines at her feet. "
   f"{HER} {GAZE} {PLAIN}",
   f"{ICON} Only a goddess's face, very large, facing us. Most of the gold has flaked away to black wood and her cheek is split by a long crack, but her eyes are undamaged and "
   f"seem alive. {HER} {GAZE} {PLAIN}"]),
 "5-ghost-photograph": ("Ghost photograph", [
   f"{PHOTO} A neglected vineyard at dusk, every vine blurred by the wind. In the middle a tall woman stands perfectly sharp and still, but half see-through, with the posts and leaves "
   f"showing through her long gown. Only the gown keeps a trace of gold. {HER} {GAZE} {PLAIN}",
   f"{PHOTO} A close portrait of a woman, with rows of grapevines showing through her face, her hair and her shoulders. Her dark eyes are the only solid thing in the picture. {HER} {GAZE} {PLAIN}"]),
 "6-woodcut": ("Woodcut", [
   f"{CUT} A storm of carved lines: vines, hills and sky all bend in the wind round one tall woman, who is the only smooth, upright, unmoving shape. {HER} {GAZE} {PLAIN}",
   f"{CUT} A woman's face, very close, cut in black with a few sure lines. From her face the carved lines spread outward and become her hair, then the night, then rows of vines. {HER} {GAZE} {PLAIN}"]),
}
