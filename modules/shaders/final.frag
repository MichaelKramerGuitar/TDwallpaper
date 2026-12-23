// The mix of looks + the music at the edges. 0 = near-real footage (dusk), 1 = mixed looks, 2 = mics, 3 = chords
// The road ahead is the form ahead: a chord starts small down the road and reaches the edge as it sounds.
// loops wrap round to the first chord; a tune that ends holds its last one
float turn(float b) { return uFoot.y > .5 ? clamp(b, 0., uFoot.z - .3) : mod(b, uFoot.z); }
vec4 mics(float b) {
    float n = uFoot.z * 16., x = turn(b) * 16., i = floor(x), j = mod(i + 1., n);
    return mix(texelFetch(sTD2DInputs[2], ivec2(int(mod(i, 1280.)), int(i / 1280.)), 0),
               texelFetch(sTD2DInputs[2], ivec2(int(mod(j, 1280.)), int(j / 1280.)), 0), x - i);
}
vec3 ctex(float i, int row) { return texelFetch(sTD2DInputs[3], ivec2(int(mod(i, 1280.)), int(i / 1280.) * 5 + row), 0).rgb; }
vec3 chord(float b, int row) {
    float n = uFoot.z * 4., x = turn(b) * 4., i = floor(x);
    return mix(ctex(i, row), ctex(mod(i + 1., n), row), x - i);
}
void main() {
    vec2 uv = vUV.st, d = uv - uVP.xy;
    float A = uSet.x, edges = uSet.y, calm = uSet.z, reach = uSet.w * 4.;
    // affect: 0 near-real, .6 the look in full, above that the music bends the picture too
    vec2 dd = d * vec2(2., 1.15);
    float far = ss(length(dd), .25, 1.), over = ss(A, .6, 1.);
    float an = atan(d.y, d.x * RES.x / RES.y);
    vec2 w = uv - d * over * far * (.10 * uNow.z + .10 * uNow.w * sin(an * 7. + uNow.x * .9));
    vec3 img = mix(radial(sTD2DInputs[0], w, .10), radial(sTD2DInputs[1], w, .10 + .16 * over), ss(A, 0., .6));

    vec2 ext = vec2(d.x > 0. ? 1. - uVP.x : uVP.x, d.y > 0. ? 1. - uVP.y : uVP.y);
    vec2 e = d / ext;
    float rho = sqrt(e.x * e.x + .55 * e.y * e.y) + 1e-4;
    float u = (atan(d.x * RES.x / RES.y, d.y)) / (2. * PI) + .5;             // starts at the bottom, wraps
    float th = u * 2. * PI;
    float b = uNow.x + min((1. / max(rho, .12) - 1.) * reach, 40.);
    float right = ss(d.x * 2., -.35, .35);

    float rag = (ring(u, 17., 8.) - .5) * 2.6 + (ring(u + .01 * sin(b), 61., 9.) - .5) * 1.6;
    vec3 root = chord(b + max(rag, -uNow.x), 0), near = chord(b, 1);
    vec4 m = mics(b);
    float sway = .0045 * sin(b * .55 + 2. * th) + .002 * sin(b * 1.3 + 5. * th);
    float aL = ring(u + sway, 290., 1.) * .6 + ring(u + sway, 820., 2.) * .4;
    float sL = ss(aL, .54, .84) * (.2 + 1.05 * pow(m.r, 1.8));
    float aR = ring(u, 560., 3.) * .55 + ring(u, 1330., 4.) * .45;
    float sR = ss(aR, .45, .78) * (m.b + .16 * m.g * m.g) * 1.35;
    float al = mix(sL, sR, right) * ss(rho, calm * .8, .95) * edges;

    float p = ring(u, 131., 5.) * 3.;
    vec3 tone = p < 1. ? chord(b, 2) : (p < 2. ? chord(b, 3) : chord(b, 4));
    vec3 line = mix(near, tone, ss(ring(u, 440., 6.), .68, .80) * .75);
    float mist = .35 + .65 * (ring(u + .012 * sin(b * .4), 23., 7.) * .6 + ring(u + .02 * sin(b * .27 + 1.), 71., 10.) * .4);
    float am = clamp(ss(rho, calm, 1.15) * mist * .8 * edges, 0., 1.);

    img = mix(img, root, am);
    img = 1. - (1. - clamp(img, 0., 1.)) * (1. - clamp(line * al * 1.15, 0., 1.));
    img += (hash2(gl_FragCoord.xy + fract(uNow.y) * 97.).x - .5) * .028;
    fragColor = TDOutputSwizzle(vec4(clamp(img, 0., 1.) * uFoot.w, 1.));
}
