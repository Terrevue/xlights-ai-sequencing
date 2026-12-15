/*{
  "ISFVSN": "2",
  "DESCRIPTION": "Turning mirror-ball facets with coloured glints sweeping across them (magenta, cyan, purple, gold).",
  "INPUTS": []
}*/

const vec3 MAG = vec3(1.0, 0.0, 0.78);
const vec3 CYA = vec3(0.0, 0.80, 1.0);
const vec3 PUR = vec3(0.50, 0.12, 1.0);
const vec3 GOLD = vec3(1.0, 0.62, 0.05);
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
vec3 pick(float k) { k = mod(floor(k), 4.0); return k < 0.5 ? MAG : (k < 1.5 ? CYA : (k < 2.5 ? PUR : GOLD)); }
void main() {
    vec2 uv = gl_FragCoord.xy / RENDERSIZE.xy;
    float wide = step(2.0, RENDERSIZE.x / RENDERSIZE.y);
    vec2 n = mix(vec2(8.0, 14.0), vec2(16.0, 5.0), wide);
    vec2 g = uv * n;
    g.x += TIME * 0.55;
    vec2 cell = floor(g);
    vec2 f = fract(g);
    float grout = smoothstep(0.0, 0.14, f.x) * smoothstep(0.0, 0.14, f.y) * (1.0 - smoothstep(0.86, 1.0, f.x)) * (1.0 - smoothstep(0.86, 1.0, f.y));
    float h = hash(cell);
    float sweep = sin(cell.x * 0.9 + cell.y * 1.7 - TIME * 2.4 + h * 2.0);
    float glint = pow(max(sweep, 0.0), 3.0);
    float beam = pow(max(sin(uv.y * 5.0 + uv.x * 2.0 - TIME * 0.9), 0.0), 3.0);
    vec3 tint = pick(h * 4.0 + floor(TIME * 0.5 + h * 3.0));
    vec3 col = tint * (0.10 + 0.10 * h) + tint * (0.90 * glint + 0.45 * beam);
    gl_FragColor = vec4(min(col * grout, vec3(1.0)), 1.0);
}
