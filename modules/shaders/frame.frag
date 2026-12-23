// Footage (dashboard already cropped) framed for the output. 0 = footage, 1 = footage blurred wide.
void main() {
    vec2 uv = vUV.st;
    vec3 c;
    float wh = min(uFoot.x / .8333, 1.), ww = min(.8333 / uFoot.x, 1.);      // how much of the clip the wide column shows
    if (uVP.z < .5) {
        c = texture(sTD2DInputs[0], vec2(uFoot.y + (uv.x - .5) * min(.5625 / uFoot.x, 1.), uv.y)).rgb;
    } else {
        float s = .469, x = (uv.x - uVP.x) / s + .5;
        float a = ss(x, 0., .22) * (1. - ss(x, .78, 1.));
        vec3 side = texture(sTD2DInputs[1], vec2(uv.x, uv.y * wh)).rgb * .35;
        c = mix(side, texture(sTD2DInputs[0], vec2(.5 + (clamp(x, 0., 1.) - .5) * ww, uv.y * wh)).rgb, a);
    }
    fragColor = TDOutputSwizzle(vec4(c, 1.));
}
