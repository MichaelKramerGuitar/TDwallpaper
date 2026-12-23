// The drive (dashboard already cropped) framed for the output; two clips crossfade.
// 0, 1 = clips a and b; 2, 3 = the same, blurred wide for the sides
vec3 clip(sampler2D t, sampler2D wideTex, vec2 uv, float asp, float cx) {
    if (uVP.z < .5) return texture(t, vec2(cx + (uv.x - .5) * min(.5625 / asp, 1.), uv.y)).rgb;
    float wh = min(asp / .8333, 1.), ww = min(.8333 / asp, 1.);               // how much of the clip the wide column shows
    float x = (uv.x - .5) / .469 + .5;
    float a = ss(x, 0., .22) * (1. - ss(x, .78, 1.));
    vec3 side = texture(wideTex, vec2(uv.x, uv.y * wh)).rgb * .35;
    return mix(side, texture(t, vec2(.5 + (clamp(x, 0., 1.) - .5) * ww, uv.y * wh)).rgb, a);
}
void main() {
    vec3 c = clip(sTD2DInputs[0], sTD2DInputs[2], vUV.st, uClips.x, uClips.y);
    if (uFoot.x > 0.) c = mix(c, clip(sTD2DInputs[1], sTD2DInputs[3], vUV.st, uClips.z, uClips.w), uFoot.x);
    fragColor = TDOutputSwizzle(vec4(c, 1.));
}
