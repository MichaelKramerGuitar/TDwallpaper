// Footage (dashboard already cropped) framed for the output. 0 = footage, 1 = footage blurred wide.
void main() {
    vec2 uv = vUV.st;
    vec3 c;
    if (uVP.z < .5) {
        c = texture(sTD2DInputs[0], vec2(.55 + (uv.x - .5) * .9, uv.y)).rgb;
    } else {
        float s = .469, x = (uv.x - uVP.x) / s + .5;
        float a = ss(x, 0., .22) * (1. - ss(x, .78, 1.));
        vec3 side = texture(sTD2DInputs[1], vec2(uv.x, uv.y * .75)).rgb * .35;
        c = mix(side, texture(sTD2DInputs[0], vec2(clamp(x, 0., 1.), uv.y * .75)).rgb, a);
    }
    fragColor = TDOutputSwizzle(vec4(c, 1.));
}
