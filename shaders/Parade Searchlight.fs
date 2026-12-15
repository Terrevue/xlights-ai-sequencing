/*{
  "ISFVSN": "2",
  "DESCRIPTION": "An oblique shaft of pale light travels through shallow layers of smoke.",
  "INPUTS": []
}*/
void main() {
    vec2 uv = gl_FragCoord.xy / RENDERSIZE.xy;
    float t = TIME;
    float path = 0.5 + 0.45 * sin(t * 0.62 - 1.1);
    float distanceToBeam = abs(uv.x + 0.28 * (uv.y - 0.5) - path);
    float mist = 0.5 + 0.24 * sin(13.0 * uv.y + 5.5 * uv.x - t * 0.42)
                     + 0.18 * sin(15.0 * uv.x - 4.0 * uv.y + t * 0.67);
    float spill = 1.0 - smoothstep(0.04, 0.35, distanceToBeam);
    float core = 1.0 - smoothstep(0.008, 0.065, distanceToBeam);
    float silver = 0.045 + 0.10 * mist + (0.27 + 0.19 * mist) * spill + 0.19 * core;
    gl_FragColor = vec4(vec3(silver), 1.0);
}
