// Points: the bridge as grains of light; the drums shake them loose from the edges inward. 0 = frame
void main() {
    vec2 px = vec2(RES.x / RES.y, 1.);
    float n = 150.;
    vec2 g = vUV.st * px * n, id = floor(g);
    vec3 c = vec3(.02, .02, .04);
    for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
        vec2 q = id + vec2(i, j), h = hash2(q);
        vec2 home = (q + .2 + .6 * h) / n / px;
        vec2 d = home - uVP.xy;
        float out_ = ss(length(d * vec2(2., 1.15)), .15, 1.);
        vec3 s = texture(sTD2DInputs[0], home).rgb;
        float y = lum(s);
        vec2 at = q + .2 + .6 * h + normalize(d * px + 1e-4) * uNow.z * out_ * 1.5 * h.x
                + .35 * vec2(sin(uNow.x * 1.5 + h.x * 6.3), cos(uNow.x * 1.2 + h.y * 6.3)) * (.3 + uNow.w);
        float r = .16 + .62 * pow(y, .8);
        vec3 col = mix(s * 1.25, (h.y < .7 ? uRoot.rgb : uTone1.rgb) * (y * 1.5 + .12), .25 + .5 * out_);
        c = max(c, col * ss(r - length(g - at), 0., .30));
    }
    fragColor = vec4(clamp(c, 0., 1.), 1.);
}
