// Screen transform of Corona 13 as GLSL (WebGL2 / GLSL ES 3.00, highp). Input: linear light in Corona units and the camera's ev. Output is display coded: write it to the canvas as it is.
// Chain: linear sRGB light -> simple exposure (x 2^ev) -> [white balance 6500 K, tint 0, contrast 1, saturation 0: neutral] -> ACES OT -> gamma 1/2.2.
// Measured on 786 432 channels, input 2^-13 .. 2^12, all colours: mean difference 0.00001, largest 0.019 of an 8 bit step. For another Corona version or other operators run ton_dogrula.ps1.
// three.js: renderer.toneMapping = NoToneMapping and no <tonemapping_fragment>/<colorspace_fragment>. Its sRGB curve is not 1/2.2 (up to 8.5 steps darker in the shadows);
// its ACESFilmicToneMapping is the same curve but divides the input by 0.6 first.

vec3 coronaAcesOt(vec3 v) {                 // exposed linear sRGB in, linear 0..1 out (no gamma, not clamped)
	v = vec3(
		0.59719 * v.r + 0.35458 * v.g + 0.04823 * v.b,
		0.07600 * v.r + 0.90834 * v.g + 0.01566 * v.b,
		0.02840 * v.r + 0.13383 * v.g + 0.83777 * v.b);
	v = (v * (v + 0.0245786) - 0.000090537) / (v * (0.983729 * v + 0.4329510) + 0.238081);
	return vec3(
		 1.60475 * v.r - 0.53108 * v.g - 0.07367 * v.b,
		-0.10208 * v.r + 1.10813 * v.g - 0.00605 * v.b,
		-0.00327 * v.r - 0.07276 * v.g + 1.07602 * v.b);
}

vec3 coronaTon(vec3 isik, float ev) {
	vec3 v = clamp(isik, 0.0, 60000.0) * exp2(ev);
	return pow(clamp(coronaAcesOt(v), 0.0, 1.0), vec3(1.0 / 2.2));
}

vec3 coronaTonKum(vec3 isik, float ev, vec2 piksel) { // the same + triangular noise of +-1 step against banding; piksel = gl_FragCoord.xy
	vec3 e = coronaTon(isik, ev);
	vec3 p = fract(vec3(piksel.xyx) * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yzx + 33.33);
	vec3 q = fract(vec3(piksel.yxy + 71.7) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33);
	vec3 n = fract((p.xxy + p.yzz) * p.zyx) - fract((q.xxy + q.yzz) * q.zyx);
	return clamp(e + n / 255.0, 0.0, 1.0);
}

// Corona's "max sample intensity" (value 6) as seen in glossy reflections. Only for roughness > 0 and for everything except CoronaLights
// (light materials, self illumination, lit surfaces). L: light seen in the reflection before the material factor, ev: camera exposure.
vec3 coronaYansimaKirp(vec3 L, float ev) {
	float s = dot(L, vec3(0.2120, 0.3922, 0.3958)) * exp2(ev);
	return s > 5.4892 ? L * (5.4892 / s) : L;
}