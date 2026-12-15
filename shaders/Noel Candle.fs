/*{
  "ISFVSN": "2",
  "DESCRIPTION": "Warm gold candle glow drifting slowly upward with a few sparks. Bridge and final-note look.",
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
    vec2 s = uv * mix(vec2(2.0, 3.0), vec2(4.0, 1.2), wide);
    float a = sin(s.x * 6.283 + 1.3 * sin(s.y * 2.2 - TIME * 0.35)) * 0.5 + 0.5;
    float b = sin(s.y * 4.1 - TIME * 0.55 + 2.0 * sin(s.x * 3.1 + TIME * 0.21)) * 0.5 + 0.5;
    float glow = smoothstep(0.25, 0.95, a * b + 0.25 * b);
    float flick = 0.88 + 0.12 * sin(TIME * 5.3 + s.x * 4.0);
    vec3 amber = vec3(0.55, 0.16, 0.0);
    vec3 col = mix(amber * 0.25, GOLD, glow) * (0.30 + 0.70 * glow) * flick;
    col += WARM * sparkle(0.30, 0.07) * 0.8;
    gl_FragColor = vec4(min(col, vec3(1.0)), 1.0);
}
