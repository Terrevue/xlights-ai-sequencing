/*{
  "ISFVSN": "2",
  "DESCRIPTION": "Broad silver chevrons climb like the braid on a parade uniform.",
  "INPUTS": []
}*/
void main() {
    vec2 uv = gl_FragCoord.xy / RENDERSIZE.xy;
    float folded = abs(2.0 * uv.x - 1.0);
    float phase = fract(2.1 * uv.y + 0.85 * folded - TIME * 0.40);
    float edge = clamp(1.4 / RENDERSIZE.y, 0.018, 0.10);
    float braid = 1.0 - smoothstep(0.085, 0.085 + edge, abs(phase - 0.42));
    float piping = 1.0 - smoothstep(0.025, 0.025 + edge, abs(phase - 0.66));
    float silver = 0.012 + braid * mix(0.48, 0.89, uv.y) + 0.40 * piping;
    gl_FragColor = vec4(vec3(silver), 1.0);
}
