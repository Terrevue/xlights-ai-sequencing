/*{
  "ISFVSN": "2",
  "DESCRIPTION": "Coloured light beams fanning down from the top and turning, like spots off a mirror ball.",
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
    vec2 p = vec2((uv.x - 0.5) * mix(1.0, 3.0, wide), 1.08 - uv.y);
    float ang = atan(p.x, p.y);
    float n = mix(5.0, 4.0, wide);
    float ph = ang * n + TIME * 1.1 + 0.6 * sin(TIME * 0.5);
    float ray = pow(max(sin(ph), 0.0), 2.5);
    vec3 col = pick(floor(ph / 6.28318) + 40.0) * ray * (0.55 + 0.45 * smoothstep(0.0, 0.5, length(p)));
    float ph2 = -ang * (n - 2.0) + TIME * 0.7 + 2.0;
    col += pick(floor(ph2 / 6.28318) + 42.0) * pow(max(sin(ph2), 0.0), 4.0) * 0.55;
    gl_FragColor = vec4(min(col, vec3(1.0)), 1.0);
}
