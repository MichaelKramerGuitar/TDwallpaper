// Shared by every pass. Colours come from the synesthesia palette through uRoot / uTone*.
uniform vec4 uNow;      // beat 0..160, seconds, drum attack, guitar/bass mids
uniform vec4 uSet;      // affect, edges, calm, reach (bars ahead)
uniform vec4 uVP;       // vanishing point x, y (0..1, from the bottom), wide layout 0/1, lows
uniform vec4 uFoot;     // crossfade a -> b, 1 = the tune ends (no wrap), beats in the walk, fade to black (1 = full picture)
uniform vec4 uClips;    // clip a: aspect (w/h), centre x; clip b: aspect, centre x
uniform vec4 uRoot, uTone1, uTone2, uTone3;
out vec4 fragColor;
#define RES uTDOutputInfo.res.zw
#define PI 3.14159265

float ss(float x, float a, float b) { float t = clamp((x - a) / (b - a), 0., 1.); return t * t * (3. - 2. * t); }
float lum(vec3 c) { return dot(c, vec3(.3, .59, .11)); }
float hash(float n, float s) { return fract(sin(n * 12.9898 + s * 78.233) * 43758.5453); }
vec2 hash2(vec2 p) { return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453); }
// smooth noise around the circle (u wraps: no seam)
float ring(float u, float n, float s) {
    float x = fract(u) * n, i = floor(x), f = x - i;
    f = f * f * (3. - 2. * f);
    return mix(hash(i, s), hash(mod(i + 1., n), s), f);
}
vec3 radial(sampler2D t, vec2 uv, float amount) {        // sharp in the middle, melting outward
    vec2 d = uv - uVP.xy;
    float k = ss(length(d * vec2(2., 1.15)), .38, 1.);
    vec3 c = vec3(0.);
    for (int i = 0; i < 10; i++) c += texture(t, uv - d * amount * k * float(i) / 10.).rgb;
    return c / 10.;
}
