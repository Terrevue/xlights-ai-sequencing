/*{
  "ISFVSN": "2",
  "DESCRIPTION": "Candy-cane swirl in red and green with gold seams. Chorus look for We Need a Little Christmas.",
  "INPUTS": []
}*/

const vec3 RED = vec3(1.0, 0.04, 0.03);
const vec3 GREEN = vec3(0.0, 0.85, 0.12);
const vec3 GOLD = vec3(1.0, 0.56, 0.05);
const vec3 WARM = vec3(1.0, 0.80, 0.42);
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float sparkle(float rate, float amount) {
    vec2 c = floor(gl_FragCoord.xy);
    float h = hash(c);
    float ph = fract(h * 13.0 + TIME * rate * (0.6 + 0.8 * hash(c + 7.3)));
    return step(1.0 - amount, hash(c + 3.1)) * smoothstep(0.80, 0.93, ph) * (1.0 - smoothstep(0.93, 1.0, ph));
}
void main() {
    vec2 uv = gl_FragCoord.xy / RENDERSIZE.xy;
    float wide = step(2.0, RENDERSIZE.x / RENDERSIZE.y);
    float w = uv.x * mix(2.0, 4.0, wide) + uv.y * mix(2.4, 0.9, wide) + 0.05 * sin(uv.y * 12.0 + TIME * 1.7);
    float p = fract(w - TIME * 0.42);
    float r = smoothstep(0.00, 0.06, p) * (1.0 - smoothstep(0.36, 0.42, p));
    float g = smoothstep(0.50, 0.56, p) * (1.0 - smoothstep(0.86, 0.92, p));
    float seam = (1.0 - smoothstep(0.0, 0.035, abs(p - 0.46))) + (1.0 - smoothstep(0.0, 0.035, abs(p - 0.96)));
    float body_r = 0.50 + 0.50 * sin(3.14159 * clamp(p / 0.42, 0.0, 1.0));
    float body_g = 0.50 + 0.50 * sin(3.14159 * clamp((p - 0.50) / 0.42, 0.0, 1.0));
    vec3 col = RED * r * body_r + GREEN * g * body_g * 0.9 + GOLD * seam * 0.9;
    col += WARM * sparkle(0.9, 0.08);
    gl_FragColor = vec4(min(col, vec3(1.0)), 1.0);
}
