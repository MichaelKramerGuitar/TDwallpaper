// Echo: every frame leaves a trail that drifts outward and takes the chord's colour. 0 = frame, 1 = previous result
void main() {
    vec2 uv = vUV.st, d = uv - uVP.xy;
    float g = uNow.w;
    vec2 back = uVP.xy + d * (.985 - .012 * g);
    back += .0016 * vec2(sin(uv.y * 21. + uNow.x * .8), cos(uv.x * 17. - uNow.x * .6)) * (1. + 2. * g);
    vec3 p = texture(sTD2DInputs[1], back).rgb;
    vec3 c = texture(sTD2DInputs[0], uv).rgb;
    float y = lum(c);
    p = mix(p, uRoot.rgb * lum(p) * 1.5, .035) * (.955 + .02 * g);
    vec3 cur = pow(c, vec3(1.25)) * .95;
    float in_ = clamp(.10 + .75 * ss(y, .45, .85) + .35 * uNow.z, 0., 1.);
    fragColor = vec4(clamp(max(mix(p, cur, in_ * .35), cur * (.35 + .4 * in_)), 0., 1.), 1.);
}
