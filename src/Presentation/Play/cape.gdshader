shader_type canvas_item;
// His cape, held open towards us: it hangs from his shoulders and widens to the foot of the screen, grey lining out, a black edge round it. Closed,
// only its hem shows along the bottom. Drawn in dots of three units like everything else on the screen, in the lining's own five greys.
uniform vec2 size = vec2(750, 1334);
uniform float top = 0.0;               // where the cloth's own square begins: only the foot of the screen while it is closed
uniform vec2 from = vec2(375, 640);   // his feet
uniform float open = 0.0;
uniform float t = 0.0;
uniform vec2 thumb = vec2(-999);
uniform float pull = 0.0;             // how fast it is being drawn, for the folds
uniform float foot = 0.0;
const float dot_ = 3.0;

float folds(vec2 p) {
	vec2 d = p - from + vec2(0.0, 40.0);
	float a = atan(d.x, max(d.y, 1.0));
	float far = length(d) / size.y;
	return sin(a * 17.0 + sin(far * 9.0 + t * 1.1) * .35 + pull * a * 3.0) * .6 + sin(a * 41.0 + 1.7 - far * 5.0) * .25 + sin(a * 7.0 + t * .5) * .35;
}
float half_width(float y, float f) {
	float deep = clamp((y - from.y - 6.0) / (size.y - from.y), 0.0, 1.0);
	float w = size.x * .78 * pow(deep, .52) * smoothstep(0.0, 1.0, open) * (.86 + .14 * open);
	return w + 7.0 * f * step(.001, deep) + 9.0 * sin(y / 47.0 + t * 1.6);
}
void fragment() {
	vec2 p = (floor((vec2(0.0, top) + UV * (size - vec2(0.0, top))) / dot_) + .5) * dot_;
	float f = folds(p);
	vec3 black = vec3(.075, .070, .085), black_l = vec3(.135, .130, .155);
	vec4 c = vec4(0.0);
	float w = half_width(p.y, f), x = abs(p.x - from.x), down = from.y + (size.y - from.y) * smoothstep(0.0, .8, open) * 1.08;
	bool in_cloth = open > .01 && p.y > from.y + 8.0 && x < w && p.y < down + 12.0 * f;
	if (in_cloth) {
		float edge = min(w - x, (down + 12.0 * f - p.y) * .8);
		if (edge < 14.0) c = vec4(edge < 4.0 ? vec3(.03) : edge < 10.0 ? black_l : black, 1.0);
		else {
			// Light falls on it from him, so it is palest near the top and where a fold turns up.
			float l = .5 + .30 * f - .22 * (p.y - from.y) / (size.y - from.y) + .16 * smoothstep(150.0, 0.0, distance(p, thumb));
			l -= .35 * smoothstep(34.0, 14.0, edge);
			float dith = mod(floor(p.x / dot_) + floor(p.y / dot_), 2.0) * .045;
			float k = floor(clamp(l + dith, 0.0, .999) * 5.0);
			c = vec4(k < 1.0 ? vec3(.165, .165, .195) : k < 2.0 ? vec3(.215, .218, .250) : k < 3.0 ? vec3(.275, .280, .318) : k < 4.0 ? vec3(.345, .352, .395) : vec3(.425, .435, .480), 1.0);
		}
	}
	// the hem along the foot: a little of the lining turned out, gathered in the middle where it is meant to be taken hold of
	float mid = abs(p.x - size.x * .5) / (size.x * .5);
	float gather = exp(-pow((p.x - size.x * .5) / 74.0, 2.0));
	float hem = size.y - foot - 34.0 - 16.0 * gather + 6.0 * sin(p.x / 58.0 + t * .9) + 4.0 * sin(p.x / 23.0 - t * .6) + 12.0 * mid * mid + 90.0 * smoothstep(.15, .6, open);
	if (!in_cloth && p.y > hem) {
		float d = p.y - hem;
		float g = .5 + .32 * sin(p.x / 17.0 + d * .06 + sin(p.x / 41.0) * 2.0) - d * .012 + .1 * gather;
		vec3 lining = g < .3 ? vec3(.165, .165, .195) : g < .5 ? vec3(.215, .218, .250) : g < .72 ? vec3(.275, .280, .318) : vec3(.345, .352, .395);
		c = d < 4.0 ? vec4(.03, .03, .035, 1.0) : d < 8.0 ? vec4(black_l, 1.0) : d < 11.0 ? vec4(black, 1.0) : vec4(lining, 1.0);
	}
	COLOR = c;
}
