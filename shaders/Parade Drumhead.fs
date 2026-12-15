/*{
  "ISFVSN": "2",
  "DESCRIPTION": "Silver concentric ripples spread across a dark drumhead.",
  "INPUTS": []
}*/
void main() {
    vec2 uv = gl_FragCoord.xy / RENDERSIZE.xy - 0.5;
    uv.x *= RENDERSIZE.x / max(1.0, RENDERSIZE.y);
    float radius = length(uv);
    float phase = fract(1.75 * radius - TIME * 0.55);
    float edge = clamp(1.5 / RENDERSIZE.y, 0.025, 0.10);
    float crest = 1.0 - smoothstep(0.055, 0.055 + edge, abs(phase - 0.33));
    float echo = 1.0 - smoothstep(0.025, 0.025 + edge, abs(phase - 0.58));
    float light = 0.78 * crest + 0.32 * echo;
    gl_FragColor = vec4(vec3(light), 1.0);
}
