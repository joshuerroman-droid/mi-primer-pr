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

// Línea de tiempo (cuadros a 30 fps)
export const T = {
	countdownEnd: 90,
	gatesClose: 90,
	r1: 180,
	r1Point: 300,
	r2: 330,
	r2Point: 450,
	tension: 480,
	tick: 555,
	r3: 600,
	claudeHoldStart: 690,
	claudeHoldEnd: 745,
	r3Point: 760,
	reveal: 790,
	powerOff: 800,
	tie: 810,
	tieHits: [811, 838, 865],
	outro: 870,
	loopBack: 954,
	end: 960,
};

export const SUBS: {from: number; to: number; text: string}[] = [
	{from: 0, to: 89, text: 'Elige tu equipo. Tienes tres segundos.'},
	{from: 90, to: 179, text: '¿Listo? Para sobrevivir, tienes que ganar dos rondas.'},
	{from: 180, to: 329, text: 'Primera ronda. Automatizar tareas entre aplicaciones. Gemini se lleva el primer punto.'},
	{from: 330, to: 479, text: 'Segunda ronda. Setenta tareas científicas. Esta vez gana ChatGPT.'},
	{from: 480, to: 599, text: 'Espera. Si ahora gana Claude… perdemos todos.'},
	{from: 600, to: 719, text: 'Última ronda. El Último Examen de la Humanidad.'},
	{from: 720, to: 809, text: 'Claude… ochocientos dos aciertos.'},
	{from: 810, to: 869, text: 'Uno, uno, uno.'},
	{from: 870, to: 953, text: 'Revancha. ¿Con quién te alías?'},
];

export const C = {
	black: '#0B0B0F',
	purple: '#7B2CFF',
	green: '#A6FF00',
	white: '#F5F7FA',
};
