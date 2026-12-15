/*{
  "ISFVSN": "2",
  "DESCRIPTION": "Lit dance-floor tiles that change colour once per bar at 126 bpm, with a soft crossfade.",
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
    vec2 n = mix(vec2(4.0, 8.0), vec2(10.0, 3.0), wide);
    vec2 g = uv * n;
    vec2 cell = floor(g);
    vec2 f = fract(g);
    float edge = smoothstep(0.0, 0.16, f.x) * smoothstep(0.0, 0.16, f.y) * (1.0 - smoothstep(0.84, 1.0, f.x)) * (1.0 - smoothstep(0.84, 1.0, f.y));
    float bar = TIME / 1.9;
    float stepn = floor(bar);
    float mixv = smoothstep(0.70, 1.0, fract(bar));
    vec3 a = pick(hash(cell + stepn * 1.37) * 4.0);
    vec3 b = pick(hash(cell + (stepn + 1.0) * 1.37) * 4.0);
    float la = 0.35 + 0.65 * step(0.45, hash(cell + stepn * 2.11 + 9.0));
    float lb = 0.35 + 0.65 * step(0.45, hash(cell + (stepn + 1.0) * 2.11 + 9.0));
    vec3 col = mix(a * la, b * lb, mixv);
    float dome = 0.75 + 0.25 * (1.0 - length(f - 0.5) * 1.6);
    gl_FragColor = vec4(min(col * edge * dome, vec3(1.0)), 1.0);
}
