/*{
  "ISFVSN": "2",
  "DESCRIPTION": "One diagonal stripe crosses the whole buffer left to right in 0.15 time units, then leaves black (transparent under model blending).",
  "INPUTS": []
}*/
void main() {
    float aspect = RENDERSIZE.x / RENDERSIZE.y;
    vec2 p = gl_FragCoord.xy / RENDERSIZE.y;
    float prog = clamp(TIME / 0.15, 0.0, 1.0);
    float c = mix(-0.9, aspect + 0.9, prog);
    float d = (p.x + -0.55 * (p.y - 0.5)) - c;
    float core = 1.0 - smoothstep(0.05, 0.13, abs(d));
    float trail = (d < 0.0) ? 0.45 * (1.0 - smoothstep(0.0, 0.7, -d)) : 0.0;
    float a = max(core, trail) * (TIME < 0.15 ? 1.0 : 0.0);
    gl_FragColor = vec4(vec3(0.765, 0.133, 0.251) * a, a);
}
