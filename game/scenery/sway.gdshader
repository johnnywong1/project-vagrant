// Wind. Slides one end of a sprite sideways by whole pixels, a few times a second, so it stays pixel art.
// At 384x216 the slanted quad is drawn one row at a time, which shifts the rows without touching the texture.
shader_type canvas_item;
uniform float reach = 1.4;    // pixels at the moving end
uniform float speed = 1.3;
uniform bool hangs = false;   // false: rooted at the bottom, like grass; true: hung from the top, like a sign

void vertex() {
	float t = floor(TIME * 7.0) / 7.0;
	float phase = MODEL_MATRIX[3].x * 0.07;
	float gust = 0.6 + 0.4 * sin(t * 0.37 + phase * 0.3);
	float below = step(0.5, VERTEX.y);
	float moves = hangs ? below : 1.0 - below;
	VERTEX.x += moves * round(sin(t * speed + phase) * reach * gust);
}
