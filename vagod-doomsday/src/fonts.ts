import {continueRender, delayRender, staticFile} from 'remotion';

// Fuentes locales (Google Fonts, licencia OFL) para que el render no dependa de internet.
export const HEAD = 'Unbounded';
export const BODY = 'Manrope';

const files: {family: string; weight: string; subset: string; range: string}[] = [];
const LATIN = 'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD';
const LATIN_EXT = 'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, U+2C60-2C7F, U+A720-A7FF';
for (const [family, weights] of [[HEAD, ['700', '900']], [BODY, ['500', '700', '800']]] as const) {
	for (const weight of weights) {
		files.push({family, weight, subset: 'latin', range: LATIN});
		files.push({family, weight, subset: 'latin-ext', range: LATIN_EXT});
	}
}

const handle = delayRender('Cargando fuentes');
Promise.all(
	files.map((f) => {
		const face = new FontFace(f.family, `url(${staticFile(`fonts/${f.family}-${f.weight}-${f.subset}.woff2`)}) format('woff2')`, {
			weight: f.weight,
			unicodeRange: f.range,
		});
		return face.load().then((loaded) => document.fonts.add(loaded));
	}),
)
	.then(() => continueRender(handle))
	.catch((err) => {
		console.error(err);
		continueRender(handle);
	});
