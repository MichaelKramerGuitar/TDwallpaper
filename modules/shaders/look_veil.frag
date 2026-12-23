// What Veil shows: the trails, the present line on top, and a little of the real sky. 0 = trails, 1 = ink, 2 = exposure
void main() {
    vec2 uv = vUV.st;
    vec3 v = texture(sTD2DInputs[0], uv).rgb, ink = texture(sTD2DInputs[1], uv).rgb;
    vec3 soft = vec3(0.);
    for (int i = 0; i < 8; i++) { float a = float(i) * 2.39996, r = sqrt(float(i) + .5) * .004; soft += texture(sTD2DInputs[0], uv + r * vec2(cos(a) * RES.y / RES.x, sin(a))).rgb; }
    vec3 sky = pow(texture(sTD2DInputs[2], uv).rgb, vec3(1.5)) * .30;
    vec3 c = 1. - (1. - sky) * (1. - v * .75) * (1. - soft / 8. * .45);
    fragColor = vec4(clamp(max(c, ink * (.85 + .5 * uNow.z * uNow.z)), 0., 1.), 1.);
}
