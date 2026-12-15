/*{
  "ISFVSN": "2",
  "DESCRIPTION": "Slow green and gold ribbons winding upward, with a soft shimmer. Verse bed for We Need a Little Christmas.",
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
    float slope = mix(1.5, 0.5, wide);
    float w = uv.x * mix(2.0, 3.0, wide) + uv.y * slope + 0.07 * sin(uv.y * 9.4 + TIME * 0.6);
    float p = fract(w - TIME * 0.16);
    float g = smoothstep(0.02, 0.12, p) * (1.0 - smoothstep(0.40, 0.52, p));
    float au = smoothstep(0.60, 0.66, p) * (1.0 - smoothstep(0.76, 0.84, p));
    float round_g = 0.55 + 0.45 * sin(3.14159 * clamp((p - 0.02) / 0.50, 0.0, 1.0));
    float shimmer = 0.80 + 0.20 * sin(uv.x * 19.0 - uv.y * 11.0 + TIME * 1.1);
    vec3 col = vec3(0.0, 0.035, 0.008) + GREEN * g * round_g * shimmer * 0.85 + GOLD * au * 0.95;
    col += WARM * sparkle(0.35, 0.10) * 0.9;
    gl_FragColor = vec4(min(col, vec3(1.0)), 1.0);
}
