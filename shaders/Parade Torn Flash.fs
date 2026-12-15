/*{
  "ISFVSN": "2",
  "DESCRIPTION": "FLASH OVERLAY (alpha = exp(-t/0.16)) of: A torn crimson standard above a file of silhouetted marchers at dusk.",
  "INPUTS": []
}*/
float stroke(vec2 p, vec2 a, vec2 b, float r, float aa) {
    vec2 line = b - a;
    float u = clamp(dot(p-a,line) / max(dot(line,line),0.0001),0.0,1.0);
    return 1.0 - smoothstep(r, r+aa, length(p-a-u*line));
}
void main() {
    vec2 uv = gl_FragCoord.xy / RENDERSIZE.xy;
    float aa = min(0.035, 0.70 / max(1.0, RENDERSIZE.y));
    float t = TIME;
    bool portrait = RENDERSIZE.x < RENDERSIZE.y * 1.30;
    float haze = exp(-3.7 * abs(uv.y-0.32-0.06*sin(3.7*uv.x-t*0.20)));
    vec3 sky = mix(vec3(0.075,0.035,0.105),vec3(0.72,0.145,0.16),haze);
    float poleX = portrait ? 0.18 : 0.35;
    float poleTop = portrait ? 0.97 : 0.90;
    float width = portrait ? 0.91 : 0.58;
    float height = portrait ? 0.62 : 0.43;
    float u = (uv.x - poleX)/width;
    float fold = sin(9.0*u - 1.75*t + 1.7*sin(3.0*u-t*0.38));
    float top = poleTop - 0.11*u + u*0.075*fold;
    float v = (top-uv.y)/height;
    float tear = pow(0.5+0.5*sin(30.0*u + 0.8*sin(11.0*u)),6.0);
    float hem = 0.96 - smoothstep(0.15,1.0,u)*(0.48*tear + 0.16*u);
    float edge = 1.0 - 0.12*smoothstep(0.35,1.0,v)*(0.5+0.5*sin(20.0*v));
    float cloth = smoothstep(0.0,aa,u)*(1.0-smoothstep(edge-aa,edge,u))
                * smoothstep(0.0,aa,v)*(1.0-smoothstep(hem-aa,hem,v));
    vec3 crimson = mix(vec3(0.26,0.012,0.055),vec3(0.92,0.14,0.22),0.5+0.5*fold);
    float braid = 1.0-smoothstep(0.018,0.04+aa,abs(v-0.17));
    crimson = mix(crimson,vec3(0.78,0.68,0.59),braid*0.68);
    vec3 scene = mix(sky,crimson,cloth);
    float pole = stroke(uv,vec2(poleX,0.13),vec2(poleX,poleTop),portrait?0.012:0.004,aa*0.55);
    scene = mix(scene,vec3(0.54,0.47,0.47),pole);
    float ground = 0.13 + 0.025*sin(5.5*uv.x) + 0.013*sin(11.0*uv.x);
    scene = mix(scene,vec3(0.027,0.021,0.040),1.0-smoothstep(ground-aa,ground+aa,uv.y));
    if (!portrait) {
        float x = uv.x*6.0 - t*0.19;
        vec2 p = vec2((fract(x)-0.5)*0.36,uv.y-ground);
        float stepX = 0.024*sin(5.8*t+2.1*floor(x));
        float head = 1.0-smoothstep(0.024,0.024+aa,length(p-vec2(0.009,0.19)));
        float coat = stroke(p,vec2(0.0,0.15),vec2(-0.009,0.076),0.027,aa);
        float legs = max(stroke(p,vec2(-0.009,0.08),vec2(-0.014+stepX,0.0),0.010,aa),
                         stroke(p,vec2(-0.009,0.08),vec2(0.008-stepX,0.0),0.010,aa));
        scene = mix(scene,vec3(0.035,0.022,0.043),max(head,max(coat,legs)));
    }
    float env = exp(-TIME / 0.16);
    gl_FragColor = vec4(scene * env, env);
}
