// Palette swap for the distant layers. The picture holds colour numbers in its red channel; palette.png has
// one row of colours per time of day, and `hour` blends from one row to the next. Unlit: the colours are final.
shader_type canvas_item;
render_mode unshaded;
uniform sampler2D palette : filter_nearest, repeat_disable;
uniform float hour = 0.0;     // 0 is the first row
uniform int rows = 3;

void fragment() {
	vec4 number = texture(TEXTURE, UV);
	int column = int(number.r * 255.0 + 0.5);
	int row = clamp(int(floor(hour)), 0, rows - 1);
	vec3 now = texelFetch(palette, ivec2(column, row), 0).rgb;
	vec3 next = texelFetch(palette, ivec2(column, min(row + 1, rows - 1)), 0).rgb;
	COLOR = vec4(mix(now, next, clamp(hour - float(row), 0.0, 1.0)), number.a);
}
