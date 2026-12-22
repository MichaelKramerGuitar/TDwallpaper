// Ink: the bridge as a line drawing on night paper. 0 = frame
float L(vec2 o) { return lum(texture(sTD2DInputs[0], vUV.st + o / RES).rgb); }
void main() {
    float d = 1.2;
    float tl = L(vec2(-d, d)), t = L(vec2(0, d)), tr = L(vec2(d, d)), l = L(vec2(-d, 0)), r = L(vec2(d, 0)),
          bl = L(vec2(-d, -d)), b = L(vec2(0, -d)), br = L(vec2(d, -d));
    float gx = tr + 2. * r + br - tl - 2. * l - bl, gy = tl + 2. * t + tr - bl - 2. * b - br;
    float e = pow(clamp(length(vec2(gx, gy)) * 1.5 - .12, 0., 1.), .75);
    float y = L(vec2(0));
    vec3 line = mix(vec3(.93, .90, .84), uRoot.rgb * 1.2 + .15, .25 + .5 * uNow.z);
    fragColor = vec4(clamp(vec3(.03, .035, .055) + pow(y, 1.5) * .38 * uRoot.rgb + e * line * .9, 0., 1.), 1.);
}
