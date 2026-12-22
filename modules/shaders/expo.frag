// Long exposure: a slow running average, lights kept longer than darks. 0 = frame, 1 = previous result
void main() {
    vec3 c = texture(sTD2DInputs[0], vUV.st).rgb, p = texture(sTD2DInputs[1], vUV.st).rgb;
    vec3 a = mix(p, c, .28);
    fragColor = vec4(max(a, p * .90 * step(.55, lum(p))), 1.);
}
