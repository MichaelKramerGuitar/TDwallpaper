// Veil: ink lines that stay in the air. Each line keeps the colour of the chord it was drawn in, drifts slowly up and
// outward like breath on cold air, and fades over several seconds. 0 = ink, 1 = previous result
void main() {
    vec2 uv = vUV.st, d = uv - uVP.xy;
    float t = uNow.y;
    vec2 wind = .0011 * vec2(sin(uv.y * 9. + t * .21) + .6 * sin(uv.y * 23. - t * .13 + uv.x * 5.),
                             cos(uv.x * 8. - t * .17) + .6 * cos(uv.x * 19. + t * .11));
    vec2 from = uv - d * (.0022 + .0016 * uNow.w) + wind * (.6 + .8 * uNow.w) - vec2(0., .0007);
    vec3 p = texture(sTD2DInputs[1], from).rgb * .972;
    vec3 ink = texture(sTD2DInputs[0], uv).rgb;
    vec3 line = max(ink - .10, 0.) * 1.1;
    vec3 trail = max(p, line * (.5 + 1.0 * uNow.z * uNow.z));
    fragColor = vec4(clamp(trail, 0., 1.), 1.);
}
