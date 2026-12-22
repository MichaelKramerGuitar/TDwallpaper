// Wash: night, lit only by the chord. 0 = frame, 1 = exposure
void main() {
    float y = lum(mix(texture(sTD2DInputs[0], vUV.st).rgb, texture(sTD2DInputs[1], vUV.st).rgb, .35));
    y = pow(max(y - .02, 0.), 1.4);
    vec3 dark = vec3(.03, .03, .055);
    vec3 c = dark + y * (uRoot.rgb * 1.2 + .06 - dark) + max(y - .55, 0.) * .9;
    fragColor = vec4(clamp(c, 0., 1.), 1.);
}
