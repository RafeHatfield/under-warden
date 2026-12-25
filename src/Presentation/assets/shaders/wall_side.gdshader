shader_type canvas_item;
// ART-BIBLE 3.2. A thin right-hand side that answers where the lamp is. Same arithmetic
// as an unshadered wall (tint x energy, attenuated by LIGHT_COLOR.a), scaled by how far the lamp
// stands to the side the strip faces.
uniform float away = 0.55;    // the lamp's share when it is directly behind the strip
uniform float facing = 1.15;
void light() {
	float f = mix(away, facing, smoothstep(-0.35, 0.55, LIGHT_DIRECTION.x));
	LIGHT = vec4(COLOR.rgb * LIGHT_COLOR.rgb * LIGHT_ENERGY * f, LIGHT_COLOR.a);
}
