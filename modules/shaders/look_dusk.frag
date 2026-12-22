// Dusk: the real blue hour, softened like a long exposure. 0 = frame, 1 = exposure
void main() {
    vec3 b = mix(texture(sTD2DInputs[0], vUV.st).rgb, texture(sTD2DInputs[1], vUV.st).rgb, .45);
    vec3 g = pow(mix(b, vec3(lum(b)), .5), vec3(1.25)) * vec3(.88, .94, 1.10);
    vec3 glow = vec3(0.);
    for (int i = 0; i < 12; i++) {
        float a = float(i) * 2.39996, r = sqrt(float(i) + .5) * .011;
        glow += max(texture(sTD2DInputs[1], vUV.st + r * vec2(cos(a) * RES.y / RES.x, sin(a))).rgb - .55, 0.);
    }
    fragColor = vec4(clamp(g + glow / 12. * .9, 0., 1.), 1.);
}
