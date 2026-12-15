/*{
  "ISFVSN": "2",
  "DESCRIPTION": "Black Parade 212.68-229.9 on the Everything group: the megatree's rings break out of the tree and carry its world (rippling crimson standard + searchlight) across the yard. Tree cone left transparent. TIME 0 = 212.68 s, speed 100.",
  "INPUTS": []
}*/
const vec2 C = vec2(0.856, 0.210);             // tree ring centre in the yard buffer (calibrated)
float tri(float t, float a, float b, float c, float d, float r0, float r1, float r2, float r3, out float amp) {
    // radius of the leading ring of a triplet; amp = brightness of the current ring
    amp = 0.0;
    if (t < a) return -1.0;
    if (t < b) { amp = 0.60; return mix(r0, r1, (t - a) / (b - a)); }
    if (t < c) { amp = 0.75; return mix(r1, r2, (t - b) / (c - b)); }
    if (t < d) { amp = 0.90; return mix(r2, r3, sqrt((t - c) / (d - c))); }
    return 99.0;
}
void main() {
    float aspect = RENDERSIZE.x / RENDERSIZE.y;
    vec2 uv = gl_FragCoord.xy / RENDERSIZE.xy;
    vec2 p = vec2(uv.x * aspect, uv.y);
    vec2 c = vec2(C.x * aspect, C.y);
    float dist = length(p - c);
    float t = TIME;

    // leave the megatree itself alone (cone: base v .069 u .769-.944, apex v .775)
    float hw = 0.0875 * clamp((0.775 - uv.y) / 0.706, 0.0, 1.0) + 0.03;
    if (uv.y > 0.03 && uv.y < 0.81 && abs(uv.x - 0.856) < hw) { gl_FragColor = vec4(0.0); return; }

    // rings: "Do or die" (212.68 / 212.98 / 213.32 -> 213.92) and "Go and try" (218.28 / 218.52 / 218.82 -> 219.42)
    float a1, a2;
    float r1 = tri(t, 0.00, 0.30, 0.64, 1.24, 0.0, 0.40, 1.10, 2.70, a1);
    float r2 = tri(t, 5.60, 5.84, 6.14, 6.74, 0.0, 0.40, 1.10, 2.70, a2);
    float ring = 0.0;
    if (r1 > 0.0 && r1 < 90.0) ring = max(ring, a1 * (1.0 - smoothstep(0.03, 0.12, abs(dist - r1))));
    if (r2 > 0.0 && r2 < 90.0) ring = max(ring, a2 * (1.0 - smoothstep(0.03, 0.12, abs(dist - r2))));

    // the tree's world, revealed behind the first triplet's front and held after it
    float reveal = (r1 >= 90.0) ? 1.0 : (r1 < 0.0 ? 0.0 : 1.0 - smoothstep(r1 - 0.25, r1, dist));
    float fold = sin(5.5 * uv.x * aspect * 0.6 - 1.75 * t + 1.7 * sin(2.0 * uv.x * aspect * 0.6 - t * 0.38) + 2.0 * uv.y);
    vec3 cloth = mix(vec3(0.26, 0.012, 0.055), vec3(0.92, 0.14, 0.22), 0.5 + 0.5 * fold) * 0.30;
    float path = 0.5 + 0.45 * sin(t * 0.62 * 0.7 - 1.1);
    float beam = abs(uv.x + 0.28 * (uv.y - 0.5) - path);
    float light = (1.0 - smoothstep(0.03, 0.22, beam)) * 0.75 + (1.0 - smoothstep(0.006, 0.04, beam)) * 0.25;
    // searchlight swell per sung line, as on the tree: 212.68-218.28, 218.28-224.66, 224.66-229.9
    float sw = t < 5.60 ? mix(0.38, 0.85, t / 5.60) : (t < 11.98 ? mix(0.49, 1.0, (t - 5.60) / 6.38) : mix(0.60, 1.0, (t - 11.98) / 5.24));
    vec3 col = (cloth + vec3(light * sw * 0.55)) * reveal + vec3(ring);
    float fade = 1.0 - smoothstep(16.80, 17.22, t);
    col *= fade;
    float a = clamp(max(col.r, max(col.g, col.b)), 0.0, 1.0);
    gl_FragColor = vec4(col, a);
}
