/*{
  "ISFVSN": "2",
  "DESCRIPTION": "Rows of round red, green and gold ornaments that sway and glow in turn. Key change and dance break look.",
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
    vec2 n = mix(vec2(4.0, 7.0), vec2(8.0, 2.0), wide);
    vec2 g = uv * n;
    g.x += 0.5 * mod(floor(g.y), 2.0) + 0.18 * sin(TIME * 1.3 + floor(g.y) * 1.9);
    vec2 cell = floor(g);
    vec2 f = fract(g) - 0.5;
    f.y += 0.10 * sin(TIME * 2.1 + cell.x * 1.7 + cell.y * 0.9);
    float d = length(f);
    float k = mod(cell.x + cell.y * 2.0, 3.0);
    vec3 base = k < 0.5 ? RED : (k < 1.5 ? GREEN : GOLD);
    float turn = 0.5 + 0.5 * sin(TIME * 2.6 - (cell.x + cell.y * 0.5) * 1.2);
    float ball = 1.0 - smoothstep(0.30, 0.48, d);
    float glint = 1.0 - smoothstep(0.0, 0.16, length(f - vec2(-0.12, 0.12)));
    vec3 col = base * ball * (0.50 + 0.50 * turn) + WARM * glint * ball * 0.45 * turn;
    col += vec3(0.0, 0.03, 0.006);
    gl_FragColor = vec4(min(col, vec3(1.0)), 1.0);
}
