shader_type canvas_item;
// ART-BIBLE 3.2. The floor past a wall's cut corner. The floor's own light response (tier1_polish),
// but its cell is inside the wall's shadow shape, so the lamp reaches it only from the open side.
uniform sampler2D polish_tex : filter_nearest, repeat_disable;
uniform float polish_exp = 2.0;
uniform float polish_gain = 1.0;
uniform float shoulder_knee = 0.75;
uniform float shoulder_ceiling = 0.92;
uniform float spec_shade = 1.0;
uniform float albedo_median = 0.446;
void light() {
	float delivered = clamp(LIGHT_COLOR.a * LIGHT_ENERGY, 0.0, 1.0);
	vec4 diffuse = vec4(COLOR.rgb * LIGHT_COLOR.rgb * LIGHT_ENERGY, COLOR.a * LIGHT_COLOR.a);
	float polish = texture(polish_tex, UV).r;
	float spec = polish * polish_gain * pow(delivered, polish_exp);
	float albedo = dot(COLOR.rgb, vec3(0.2126, 0.7152, 0.0722));
	float shade = clamp(albedo / max(albedo_median, 1e-4), 0.0, 2.0);
	spec *= mix(1.0, shade, spec_shade);
	vec3 lit = diffuse.rgb + LIGHT_COLOR.rgb * spec;
	float a = diffuse.a;
	float ml = clamp(delivered, 0.0, 1.0);
	float sl = ml;
	if (ml > shoulder_knee) {
		float d = max(shoulder_ceiling - shoulder_knee, 1e-4);
		sl = shoulder_knee + d * (1.0 - exp(-(ml - shoulder_knee) / d));
	}
	lit *= (ml > 1e-6) ? (sl / ml) : 1.0;
	vec2 d2 = normalize(LIGHT_DIRECTION.xy + vec2(0.0001));
	float open_side = max(smoothstep(-0.05, 0.4, d2.x), smoothstep(-0.05, 0.4, -d2.y));   // from the east or the north nothing is in the way
	LIGHT = vec4(lit * mix(0.3, 1.0, open_side), a);
}
