// Datos verificados en artificialanalysis.ai el 15/12/2026.
// Cada equipo usa el mismo modelo y configuración en las tres pruebas.

export type TeamId = 'chatgpt' | 'gemini' | 'claude';

export const TEAMS: {id: TeamId; name: string; company: string; model: string}[] = [
	{id: 'chatgpt', name: 'CHATGPT', company: 'OpenAI', model: 'GPT-6.3 Astra · Persistent'},
	{id: 'gemini', name: 'GEMINI', company: 'Google', model: 'Gemini 4 Neon · Xhigh'},
	{id: 'claude', name: 'CLAUDE', company: 'Anthropic', model: 'Claude Fable 5.2 · Max'},
];

export const ROUNDS = [
	{
		label: 'RONDA 1',
		title: 'AUTOMATIZAR TAREAS ENTRE APPS',
		bench: 'AutomationBench-AA',
		scores: {chatgpt: 74.8, gemini: 79.3, claude: 76.4} as Record<TeamId, number>,
		winner: 'gemini' as TeamId,
	},
	{
		label: 'RONDA 2',
		title: '70 TAREAS CIENTÍFICAS',
		bench: 'Terminal-Bench-Science 0.1',
		scores: {chatgpt: 79.0, gemini: 70.0, claude: 73.3} as Record<TeamId, number>,
		winner: 'chatgpt' as TeamId,
	},
	{
		label: 'ÚLTIMA RONDA',
		title: 'EL ÚLTIMO EXAMEN DE LA HUMANIDAD',
		bench: 'HLE-Diamond · 1 000 preguntas',
		scores: {chatgpt: 74.6, gemini: 71.3, claude: 80.2} as Record<TeamId, number>,
		winner: 'claude' as TeamId,
	},
];

export const SOURCE = 'Fuente: Artificial Analysis · 15/12/2026';

export const fmt = (v: number) => v.toFixed(1).replace('.', ',') + ' %';

// Línea de tiempo (cuadros a 30 fps), marcada por la locución
export const T = {
	countdownEnd: 90,
	gatesClose: 90,
	r1: 180,
	r1Point: 290, // «Gemini se lleva…»
	r2: 354,
	r2Point: 463, // «…gana ChatGPT»
	tension: 510,
	tick: 579,
	r3: 645,
	claudeHoldStart: 735,
	claudeHoldEnd: 789, // «ochocientos…»
	r3Point: 789,
	reveal: 836,
	powerOff: 852,
	tie: 864,
	tieHits: [870, 894, 918],
	outro: 942,
	loopBack: 1038,
	end: 1050,
};

// Locución: archivo y segundo en que empieza
export const VO: {src: string; at: number}[] = [
	{src: 'vo1.wav', at: 0.1},
	{src: 'vo2.wav', at: 3.1},
	{src: 'vo3.wav', at: 6.3},
	{src: 'vo4.wav', at: 12.0},
	{src: 'vo5a.wav', at: 17.3},
	{src: 'vo5b.wav', at: 19.9},
	{src: 'vo6.wav', at: 21.6},
	{src: 'vo7a.wav', at: 25.4},
	{src: 'vo7b.wav', at: 26.3},
	{src: 'vo8.wav', at: 29.0},
	{src: 'vo8.wav', at: 29.8},
	{src: 'vo8.wav', at: 30.6},
	{src: 'vo9.wav', at: 31.6},
];

// Subtítulos por bloques; cada palabra con su segundo exacto
type W = [string, number];
const chunk = (base: number, end: number, words: W[]) => ({
	from: Math.round(base * 30),
	to: Math.round((base + end) * 30),
	words: words.map(([w, t]) => ({w, f: Math.round((base + t) * 30)})),
});
export const SUBS = [
	chunk(0.1, 2.6, [['Elige', 0], ['tu', 0.3], ['equipo.', 0.5], ['Tienes', 1.06], ['tres', 1.24], ['segundos.', 1.56]]),
	chunk(3.1, 3.2, [['¿Listo?', 0], ['Para', 0.52], ['sobrevivir,', 0.62], ['tienes', 1.28], ['que', 1.54], ['ganar', 1.78], ['dos', 2.14], ['rondas.', 2.28]]),
	chunk(6.3, 3.3, [['Primera', 0], ['ronda.', 0.36], ['Automatizar', 1.0], ['tareas', 1.64], ['entre', 2.12], ['aplicaciones.', 2.3]]),
	chunk(9.6, 2.0, [['Gemini', 0.08], ['se', 0.5], ['lleva', 0.66], ['el', 0.92], ['primer', 1.04], ['punto.', 1.26]]),
	chunk(12.0, 2.66, [['Segunda', 0], ['ronda.', 0.36], ['Setenta', 0.96], ['tareas', 1.28], ['científicas.', 1.74]]),
	chunk(14.66, 2.0, [['Esta', 0.06], ['vez', 0.28], ['gana', 0.44], ['ChatGPT.', 0.78]]),
	chunk(17.3, 3.8, [['Espera.', 0], ['Si', 0.46], ['ahora', 0.6], ['gana', 0.82], ['Claude…', 1.16], ['perdemos', 2.6], ['todos.', 3.1]]),
	chunk(21.6, 3.0, [['Última', 0], ['ronda.', 0.34], ['El', 1.04], ['Último', 1.1], ['Examen', 1.38], ['de', 1.92], ['la', 2.0], ['Humanidad.', 2.08]]),
	chunk(25.4, 2.7, [['Claude…', 0], ['ochocientos', 0.9], ['dos', 1.55], ['aciertos.', 1.92]]),
	chunk(29.0, 2.3, [['Uno,', 0], ['uno,', 0.8], ['uno.', 1.6]]),
	chunk(31.6, 2.2, [['Revancha.', 0], ['¿Con', 0.52], ['quién', 0.74], ['te', 0.96], ['alías?', 1.2]]),
];

export const C = {
	black: '#0B0B0F',
	purple: '#7B2CFF',
	green: '#A6FF00',
	white: '#F5F7FA',
};
