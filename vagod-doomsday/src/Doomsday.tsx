import React from 'react';
import {
	AbsoluteFill,
	Audio,
	Img,
	Sequence,
	interpolate,
	spring,
	staticFile,
	useCurrentFrame,
	useVideoConfig,
	Easing,
} from 'remotion';
import {BODY, HEAD} from './fonts';
import {Avatar} from './Avatar';
import {C, ROUNDS, SOURCE, SUBS, T, TEAMS, TeamId, fmt} from './data';


const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.16, 1, 0.3, 1);

// Geometría (zona segura: 250 px arriba, 420 abajo, 150 a la derecha)
const CARD_W = 260;
const CARD_TOP = 330;
const CARD_H = 450;
const CENTERS: Record<TeamId, number> = {chatgpt: 175, gemini: 465, claude: 755};
const PANEL_TOP = 880;
const CONTENT_W = 930;

const pointFrame: Record<TeamId, number> = {gemini: T.r1Point, chatgpt: T.r2Point, claude: T.r3Point};

const isLoop = (f: number) => f >= T.loopBack;

// ---------------- Fondo ----------------
const Background: React.FC = () => {
	const f = useCurrentFrame();
	const tie = f >= T.tie && f < T.outro;
	const drift = Math.sin(f / 40) * 30;
	return (
		<AbsoluteFill style={{backgroundColor: C.black}}>
			<AbsoluteFill
				style={{
					background: `radial-gradient(900px 700px at ${120 + drift}px 200px, ${C.purple}55, transparent 70%),
					radial-gradient(800px 700px at ${980 - drift}px 1700px, ${C.purple}40, transparent 70%)`,
					opacity: tie ? 0.15 : 1,
				}}
			/>
			{/* rejilla sutil */}
			<AbsoluteFill
				style={{
					backgroundImage: `linear-gradient(${C.white}08 1px, transparent 1px), linear-gradient(90deg, ${C.white}08 1px, transparent 1px)`,
					backgroundSize: '60px 60px',
					opacity: 0.6,
				}}
			/>
		</AbsoluteFill>
	);
};

// ---------------- Cabecera ----------------
const Header: React.FC = () => {
	const f = useCurrentFrame();
	const op = f >= T.tie && f < T.outro ? 0 : 1;
	return (
		<div style={{position: 'absolute', top: 258, left: 45, width: 840, textAlign: 'center', opacity: op}}>
			<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 34, letterSpacing: 4, color: C.white}}>
				DOOMSDAY <span style={{color: C.purple}}>·</span> <span style={{color: C.green}}>EDICIÓN IA</span>
			</div>
		</div>
	);
};

// ---------------- Tarjetas de equipo ----------------
const TeamCard: React.FC<{id: TeamId; idx: number}> = ({id, idx}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const team = TEAMS[idx];
	const outro = f >= T.outro && !isLoop(f);
	const powered = !(f >= T.powerOff && f < T.outro);
	const tieHidden = f >= T.tie && f < T.outro;

	// mirada: en la tensión, ChatGPT y Gemini miran a Claude
	const lookIn = interpolate(f, [T.tension + 15, T.tension + 35], [0, 1], clamp);
	const lookOut = interpolate(f, [T.r3, T.r3 + 15], [1, 0], clamp);
	const look = id === 'claude' ? 0 : lookIn * lookOut;

	const won = f >= pointFrame[id] && f < T.powerOff;
	const glow = won ? 1 : 0;
	const lens = id === 'chatgpt' ? interpolate(f, [T.r2Point - 10, T.r2Point + 5], [0.35, 1], clamp) : 0.35;

	// barrido de luz inicial sobre el nombre
	const sweep = interpolate(f, [4, 34], [-40, 140], clamp);

	// entrada del retrato en el cierre
	const outroIn = outro ? spring({frame: f - T.outro - idx * 4, fps, config: {damping: 14}}) : 1;

	const border = !powered ? '#2a2733' : won ? C.green : C.purple;
	const left = CENTERS[id] - CARD_W / 2;

	return (
		<div
			style={{
				position: 'absolute',
				left,
				top: CARD_TOP + (1 - outroIn) * 60,
				width: CARD_W,
				height: CARD_H,
				borderRadius: 28,
				border: `3px solid ${border}`,
				boxShadow: powered ? `0 0 ${won ? 40 : 24}px ${border}88, inset 0 0 30px ${border}22` : 'none',
				background: 'linear-gradient(180deg, #16121f 0%, #0e0c14 100%)',
				overflow: 'hidden',
				opacity: tieHidden ? 0 : outroIn,
			}}
		>
			<div style={{position: 'absolute', top: 20, left: 30}}>
				<Avatar id={id} size={200} look={look} glow={glow} lens={lens} dim={powered ? 0 : 1} />
			</div>
			<div
				style={{
					position: 'absolute',
					top: 238,
					width: '100%',
					textAlign: 'center',
					fontFamily: HEAD,
					fontWeight: 900,
					fontSize: 34,
					color: won ? C.green : C.white,
				}}
			>
				{team.name}
			</div>
			{f < 40 && (
				<div
					style={{
						position: 'absolute',
						top: 0,
						bottom: 0,
						left: `${sweep - 30}%`,
						width: '30%',
						background: `linear-gradient(100deg, transparent, ${C.white}55, transparent)`,
						transform: 'skewX(-15deg)',
						mixBlendMode: 'screen',
						pointerEvents: 'none',
					}}
				/>
			)}
			<div style={{position: 'absolute', top: 284, width: '100%', textAlign: 'center', fontFamily: BODY, fontWeight: 700, fontSize: 19, color: '#b9b4c6'}}>
				{team.model}
			</div>
			<div style={{position: 'absolute', top: 310, width: '100%', textAlign: 'center', fontFamily: BODY, fontWeight: 500, fontSize: 17, color: '#7d7790'}}>
				{team.company}
			</div>
			<Gate idx={idx} />
		</div>
	);
};

// compuerta que se cierra sobre la parte baja de la tarjeta
const Gate: React.FC<{idx: number}> = ({idx}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	if (f >= T.outro || f < T.gatesClose - 6) return null;
	const close = spring({frame: f - (T.gatesClose - 6), fps, config: {damping: 9, stiffness: 220, mass: 0.6}});
	const powered = f < T.powerOff;
	const h = 110;
	return (
		<div
			style={{
				position: 'absolute',
				left: 0,
				bottom: 0,
				width: '100%',
				height: h,
				transform: `translateY(${(1 - close) * h}px)`,
				background: powered
					? `repeating-linear-gradient(135deg, #1b1726 0 18px, #241d35 18px 36px)`
					: '#111016',
				borderTop: `4px solid ${powered ? C.purple : '#2a2733'}`,
				display: 'flex',
				alignItems: 'center',
				justifyContent: 'center',
			}}
		>
			<svg width="34" height="40" viewBox="0 0 34 40" style={{opacity: powered ? 1 : 0.3}}>
				<rect x="3" y="17" width="28" height="21" rx="4" fill={powered ? C.white : '#555'} />
				<path d="M9 17 V11 A8 8 0 0 1 25 11 V17" fill="none" stroke={powered ? C.white : '#555'} strokeWidth="4" />
			</svg>
		</div>
	);
};

// ---------------- Casillas de victoria ----------------
const VictoryBoxes: React.FC = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	if (f < 120 || (f >= T.tie && f < T.outro) || isLoop(f)) return null;
	const outro = f >= T.outro;
	return (
		<>
			{TEAMS.map((t, idx) => {
				const appear = spring({frame: f - 120 - idx * 5, fps, config: {damping: 12}});
				const filled = !outro && f >= pointFrame[t.id];
				const pop = filled ? spring({frame: f - pointFrame[t.id], fps, config: {damping: 8}}) : 0;
				return (
					<div key={t.id} style={{position: 'absolute', top: 805, left: CENTERS[t.id] - 70, display: 'flex', gap: 20, transform: `scale(${appear})`}}>
						{[0, 1].map((b) => {
							const on = b === 0 && filled;
							const off = f >= T.powerOff && f < T.outro;
							return (
								<div
									key={b}
									style={{
										width: 60,
										height: 52,
										borderRadius: 12,
										border: `3px solid ${on ? C.green : off ? '#2a2733' : C.purple}`,
										background: on ? C.green : 'transparent',
										boxShadow: on && !off ? `0 0 ${20 + pop * 20}px ${C.green}` : 'none',
										transform: on ? `scale(${1 + (1 - pop) * 0.4})` : undefined,
										opacity: off && on ? 0.35 : 1,
									}}
								/>
							);
						})}
					</div>
				);
			})}
		</>
	);
};

// ---------------- Cuenta regresiva ----------------
const Countdown: React.FC = () => {
	const f = useCurrentFrame();
	const loop = isLoop(f);
	if (f >= T.countdownEnd && !loop) return null;
	const local = loop ? 0 : f;
	const n = 3 - Math.floor(local / 30);
	const k = local % 30;
	const scale = interpolate(k, [0, 8, 30], [1.4, 1, 0.92], clamp);
	const op = loop ? interpolate(f, [T.loopBack, T.end - 1], [0, 1], clamp) : interpolate(k, [0, 4, 24, 30], [0, 1, 1, 0.2], clamp);
	return (
		<div style={{position: 'absolute', top: PANEL_TOP + 20, left: 45, width: 840, textAlign: 'center', opacity: op}}>
			<div style={{fontFamily: BODY, fontWeight: 800, fontSize: 34, color: C.white, letterSpacing: 2}}>ELIGE TU EQUIPO</div>
			<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 300, color: C.green, lineHeight: 1.1, transform: `scale(${scale})`, textShadow: `0 0 60px ${C.green}66`}}>
				{n}
			</div>
		</div>
	);
};

// ---------------- Elección bloqueada ----------------
const Locked: React.FC = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	if (f < T.gatesClose || f >= T.r1) return null;
	const s = spring({frame: f - T.gatesClose - 4, fps, config: {damping: 10, stiffness: 200}});
	const shake = f < T.gatesClose + 10 ? Math.sin(f * 3) * (T.gatesClose + 10 - f) * 1.5 : 0;
	const out = interpolate(f, [T.r1 - 8, T.r1], [1, 0], clamp);
	return (
		<div style={{position: 'absolute', top: PANEL_TOP + 120, left: 45, width: 840, textAlign: 'center', opacity: out, transform: `translateX(${shake}px)`}}>
			<div
				style={{
					display: 'inline-block',
					fontFamily: HEAD,
					fontWeight: 900,
					fontSize: 64,
					color: C.white,
					border: `6px solid ${C.white}`,
					padding: '16px 30px',
					borderRadius: 14,
					transform: `scale(${2 - s}) rotate(-4deg)`,
					opacity: s,
				}}
			>
				ELECCIÓN
				<br />
				BLOQUEADA
			</div>
			<div style={{marginTop: 40, fontFamily: BODY, fontWeight: 800, fontSize: 36, color: C.green, opacity: interpolate(f, [125, 140], [0, 1], clamp)}}>
				2 VICTORIAS PARA SOBREVIVIR
			</div>
		</div>
	);
};

// ---------------- Rondas ----------------
const RoundHeader: React.FC<{r: number; start: number}> = ({r, start}) => {
	const f = useCurrentFrame();
	const round = ROUNDS[r];
	const inn = interpolate(f, [start, start + 12], [0, 1], {...clamp, easing: ease});
	return (
		<div style={{transform: `translateY(${(1 - inn) * 30}px)`, opacity: inn}}>
			<div style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, color: C.green, letterSpacing: 3}}>{round.label}</div>
			<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: r === 2 ? 46 : 52, color: C.white, lineHeight: 1.1, marginTop: 6}}>{round.title}</div>
			<div style={{fontFamily: BODY, fontWeight: 700, fontSize: 26, color: '#b9b4c6', marginTop: 10}}>{round.bench}</div>
		</div>
	);
};

const BAR_MAX = 520;

const BarRow: React.FC<{id: TeamId; value: number; shown: number; label: string; win: boolean; y: number; dim?: boolean}> = ({
	id,
	value,
	shown,
	label,
	win,
	y,
	dim,
}) => {
	const team = TEAMS.find((t) => t.id === id)!;
	const w = (shown / 100) * BAR_MAX;
	return (
		<div style={{position: 'absolute', top: y, left: 0, width: CONTENT_W - 45, height: 64, display: 'flex', alignItems: 'center', opacity: dim ? 0.4 : 1}}>
			<div style={{width: 170, fontFamily: HEAD, fontWeight: 700, fontSize: 24, color: win ? C.green : C.white}}>{team.name}</div>
			<div style={{width: BAR_MAX, height: 40, borderRadius: 10, background: '#1c1828', position: 'relative', overflow: 'hidden'}}>
				<div
					style={{
						position: 'absolute',
						left: 0,
						top: 0,
						bottom: 0,
						width: w,
						borderRadius: 10,
						background: win ? C.green : `linear-gradient(90deg, ${C.purple}, #a06bff)`,
						boxShadow: win ? `0 0 24px ${C.green}` : 'none',
					}}
				/>
			</div>
			<div style={{width: 150, textAlign: 'right', fontFamily: HEAD, fontWeight: 900, fontSize: 30, color: win ? C.green : C.white}}>{label}</div>
		</div>
	);
};

const Round12: React.FC<{r: 0 | 1}> = ({r}) => {
	const f = useCurrentFrame();
	const start = r === 0 ? T.r1 : T.r2;
	const end = r === 0 ? T.r2 : T.tension;
	const point = r === 0 ? T.r1Point : T.r2Point;
	if (f < start || f >= end) return null;
	const round = ROUNDS[r];
	const out = interpolate(f, [end - 8, end], [1, 0], clamp);
	// orden: ronda 1 fijo; ronda 2 empieza en el orden fijo y se reordena por puntaje
	const fixed = TEAMS.map((t) => t.id);
	const sorted = [...fixed].sort((a, b) => round.scores[b] - round.scores[a]);
	const reorder = r === 1 ? interpolate(f, [start + 55, start + 85], [0, 1], {...clamp, easing: ease}) : 0;
	return (
		<div style={{position: 'absolute', top: PANEL_TOP, left: 45, width: 840, opacity: out}}>
			<RoundHeader r={r} start={start} />
			<div style={{position: 'relative', marginTop: 28, height: 214}}>
				{fixed.map((id, i) => {
					const grow = interpolate(f, [start + 15 + i * 6, start + 50 + i * 6], [0, 1], {...clamp, easing: ease});
					const v = round.scores[id] * grow;
					const y0 = i * 70;
					const y1 = sorted.indexOf(id) * 70;
					const win = f >= point && id === round.winner;
					return <BarRow key={id} id={id} value={round.scores[id]} shown={v} label={fmt(v)} win={win} y={y0 + (y1 - y0) * reorder} />;
				})}
			</div>
			<div style={{fontFamily: BODY, fontWeight: 500, fontSize: 20, color: '#8a8499', marginTop: 10}}>{SOURCE}</div>
		</div>
	);
};

// Gemini enlaza tres ventanas (ronda 1)
const GeminiWindows: React.FC = () => {
	const f = useCurrentFrame();
	if (f < T.r1 + 5 || f >= T.r2) return null;
	const p = interpolate(f, [T.r1 + 5, T.r1 + 60], [0, 1], clamp);
	const op = interpolate(f, [T.r2 - 10, T.r2], [1, 0], clamp);
	const cx = CENTERS.gemini;
	const wins = [
		{x: cx - 122, y: CARD_TOP + 70},
		{x: cx - 25, y: CARD_TOP + 8},
		{x: cx + 72, y: CARD_TOP + 70},
	];
	return (
		<svg width={1080} height={900} style={{position: 'absolute', left: 0, top: 0, opacity: op, pointerEvents: 'none', zIndex: 5}}>
			<polyline
				points={wins.map((w) => `${w.x + 25},${w.y + 16}`).join(' ')}
				fill="none"
				stroke={C.green}
				strokeWidth="3"
				strokeDasharray="400"
				strokeDashoffset={400 * (1 - p)}
			/>
			{wins.map((w, i) => (
				<g key={i} opacity={interpolate(p, [i * 0.25, i * 0.25 + 0.2], [0, 1], clamp)}>
					<rect x={w.x} y={w.y} width="50" height="34" rx="6" fill={C.black} stroke={C.white} strokeWidth="2.5" />
					<rect x={w.x} y={w.y} width="50" height="9" rx="4" fill={C.purple} />
				</g>
			))}
		</svg>
	);
};

// Marcador congelado de la tensión
const Tension: React.FC = () => {
	const f = useCurrentFrame();
	if (f < T.tension || f >= T.r3) return null;
	const inn = interpolate(f, [T.tension, T.tension + 10], [0, 1], clamp);
	const out = interpolate(f, [T.r3 - 6, T.r3], [1, 0], clamp);
	const pulse = f >= T.tick ? interpolate(f, [T.tick, T.tick + 12], [1.08, 1], clamp) : 1;
	const row = (name: string, n: number, hot: boolean) => (
		<div style={{display: 'flex', justifyContent: 'space-between', fontFamily: HEAD, fontWeight: 900, fontSize: 56, color: hot ? C.green : C.white, padding: '10px 0'}}>
			<span>{name}</span>
			<span>{n}</span>
		</div>
	);
	return (
		<div style={{position: 'absolute', top: PANEL_TOP + 10, left: 125, width: 680, opacity: inn * out, transform: `scale(${pulse})`}}>
			<div style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, color: '#b9b4c6', letterSpacing: 3, textAlign: 'center', marginBottom: 18}}>MARCADOR</div>
			{row('CHATGPT', 1, true)}
			{row('GEMINI', 1, true)}
			<div style={{height: 3, background: C.purple, margin: '8px 0'}} />
			{row('CLAUDE', 0, false)}
			<div style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, color: C.white, textAlign: 'center', marginTop: 26, opacity: interpolate(f, [T.tension + 30, T.tension + 45], [0, 1], clamp)}}>
				Si gana Claude → <span style={{color: C.green}}>1 · 1 · 1</span>
			</div>
		</div>
	);
};

// Ronda final: aciertos sobre 1 000
const claudeCount = (f: number) => {
	if (f < T.r3 + 60) return 0;
	if (f < T.claudeHoldStart) return Math.round(interpolate(f, [T.r3 + 60, T.claudeHoldStart], [0, 746], {...clamp, easing: Easing.out(Easing.quad)}));
	if (f < T.claudeHoldEnd) return 746;
	return Math.round(interpolate(f, [T.claudeHoldEnd, T.claudeHoldEnd + 5, T.reveal - 5], [746, 747, 802], clamp));
};

const Round3: React.FC = () => {
	const f = useCurrentFrame();
	if (f < T.r3 || f >= T.tie) return null;
	const round = ROUNDS[2];
	const out = interpolate(f, [T.tie - 6, T.tie], [1, 0], clamp);
	const gem = Math.round(interpolate(f, [T.r3 + 20, T.r3 + 40], [0, 713], clamp));
	const gpt = Math.round(interpolate(f, [T.r3 + 40, T.r3 + 60], [0, 746], clamp));
	const cl = claudeCount(f);
	const revealed = f >= T.reveal;
	const rows: {id: TeamId; n: number; start: number}[] = [
		{id: 'gemini', n: gem, start: T.r3 + 20},
		{id: 'chatgpt', n: gpt, start: T.r3 + 40},
		{id: 'claude', n: cl, start: T.r3 + 60},
	];
	const holding = f >= T.claudeHoldStart && f < T.claudeHoldEnd;
	return (
		<div style={{position: 'absolute', top: PANEL_TOP, left: 45, width: 840, opacity: out}}>
			<RoundHeader r={2} start={T.r3} />
			<div style={{position: 'relative', marginTop: 28, height: 214}}>
				{rows.map((r, i) => {
					const win = f >= T.r3Point && r.id === 'claude';
					const label = revealed ? fmt(round.scores[r.id]) : `${r.n}`;
					return (
						<div key={r.id} style={{opacity: f >= r.start ? 1 : 0}}>
							<BarRow
								id={r.id}
								value={round.scores[r.id]}
								shown={r.n / 10}
								label={label}
								win={win}
								y={i * 70}
								dim={f >= T.powerOff}
							/>
						</div>
					);
				})}
				{holding && (
					<div style={{position: 'absolute', right: -10, top: 2 * 70 - 34, fontFamily: BODY, fontWeight: 800, fontSize: 22, color: C.green, opacity: (f % 10) < 5 ? 1 : 0.3}}>
						¿…?
					</div>
				)}
			</div>
			<div style={{fontFamily: BODY, fontWeight: 500, fontSize: 20, color: '#8a8499', marginTop: 10}}>
				{revealed ? SOURCE : 'Aciertos sobre 1 000 · sin herramientas'}
			</div>
		</div>
	);
};

// ---------------- Empate ----------------
const Tie: React.FC = () => {
	const f = useCurrentFrame();
	if (f < T.tie || f >= T.outro) return null;
	const shown = T.tieHits.filter((h) => f >= h).length;
	const sub = interpolate(f, [T.tieHits[2], T.tieHits[2] + 4], [0, 1], clamp);
	return (
		<AbsoluteFill style={{backgroundColor: '#000', justifyContent: 'center', alignItems: 'center'}}>
			<div style={{position: 'absolute', top: 720, width: 930, textAlign: 'center'}}>
				<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 150, color: C.white, letterSpacing: 6}}>
					{['1', '1', '1'].map((n, i) => (
						<span key={i} style={{opacity: i < shown ? 1 : 0.08}}>
							{n}
							{i < 2 ? <span style={{color: C.purple}}> – </span> : null}
						</span>
					))}
				</div>
				<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 60, color: C.green, marginTop: 20, opacity: sub, letterSpacing: 2}}>NADIE SOBREVIVE</div>
			</div>
		</AbsoluteFill>
	);
};

// ---------------- Cierre ----------------
const Outro: React.FC = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	if (f < T.outro || isLoop(f)) return null;
	const local = f - T.outro;
	const txt = spring({frame: local - 6, fps, config: {damping: 12}});
	const orbit = interpolate(local, [10, 40], [-180, 0], {...clamp, easing: ease});
	const crown = spring({frame: local - 22, fps, config: {damping: 7, stiffness: 160}});
	const out = interpolate(f, [T.loopBack - 6, T.loopBack], [1, 0], clamp);
	return (
		<div style={{position: 'absolute', top: PANEL_TOP - 10, left: 45, width: 840, textAlign: 'center', opacity: out}}>
			<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 64, color: C.green, transform: `scale(${txt})`, lineHeight: 1.1}}>
				TU EQUIPO
				<br />+ ¿QUIÉN?
			</div>
			<div style={{position: 'relative', width: 300, height: 300, margin: '10px auto 0'}}>
				<Img
					src={staticFile('vg-logo.jpg')}
					style={{
						width: 300,
						height: 300,
						mixBlendMode: 'screen',
						transform: `rotate(${orbit * 0.15}deg) scale(${interpolate(local, [10, 30], [0.6, 1], clamp)})`,
						opacity: interpolate(local, [10, 20], [0, 1], clamp),
						clipPath: `inset(${(1 - crown) * 30}% 0 0 0)`,
					}}
				/>
			</div>
		</div>
	);
};

// ---------------- Subtítulos ----------------
const Subtitles: React.FC = () => {
	const f = useCurrentFrame();
	const s = SUBS.find((x) => f >= x.from && f <= x.to);
	if (!s) return null;
	const op = interpolate(f, [s.from, s.from + 4, s.to - 3, s.to], [0, 1, 1, 0], clamp);
	return (
		<div style={{position: 'absolute', top: 1395, left: 45, width: 840, textAlign: 'center', opacity: op}}>
			<span
				style={{
					fontFamily: BODY,
					fontWeight: 800,
					fontSize: 34,
					lineHeight: 1.3,
					color: C.white,
					background: '#000000aa',
					padding: '6px 14px',
					borderRadius: 10,
					boxDecorationBreak: 'clone',
					WebkitBoxDecorationBreak: 'clone',
				}}
			>
				{s.text}
			</span>
		</div>
	);
};

// ---------------- Audio ----------------
const Sfx: React.FC<{at: number; src: string; vol?: number; dur?: number}> = ({at, src, vol = 1, dur}) => (
	<Sequence from={at} durationInFrames={dur} layout="none">
		<Audio src={staticFile(`audio/${src}`)} volume={vol} />
	</Sequence>
);

const Sound: React.FC = () => (
	<>
		<Audio src={staticFile('audio/music.wav')} volume={0.5} />
		<Sfx at={0} src="vo01.mp3" vol={1} />
		<Sfx at={T.tie} src="vo08.mp3" vol={1} />
		<Sfx at={0} src="whoosh.wav" vol={0.5} />
		<Sfx at={0} src="tick.wav" vol={0.7} />
		<Sfx at={30} src="tick.wav" vol={0.7} />
		<Sfx at={60} src="tick.wav" vol={0.7} />
		<Sfx at={T.gatesClose} src="slam.wav" vol={0.9} />
		<Sfx at={T.r1Point} src="chime.wav" vol={0.6} />
		<Sfx at={T.r2Point} src="chime.wav" vol={0.6} />
		<Sfx at={T.tick} src="tick.wav" vol={1} />
		<Sfx at={T.r3 + 20} src="counter.wav" vol={0.45} dur={T.claudeHoldStart - (T.r3 + 20)} />
		<Sfx at={T.claudeHoldEnd} src="counter.wav" vol={0.45} dur={T.reveal - T.claudeHoldEnd} />
		<Sfx at={T.r3Point} src="chime.wav" vol={0.75} />
		<Sfx at={T.powerOff} src="powerdown.wav" vol={0.8} />
		{T.tieHits.map((h) => (
			<Sfx key={h} at={h} src="hit.wav" vol={0.85} />
		))}
		<Sfx at={T.outro} src="whoosh.wav" vol={0.6} />
		<Sfx at={T.outro + 24} src="chime.wav" vol={0.5} />
	</>
);

export const Doomsday: React.FC = () => {
	return (
		<AbsoluteFill style={{backgroundColor: C.black}}>
			<Background />
			<Header />
			{TEAMS.map((t, i) => (
				<TeamCard key={t.id} id={t.id} idx={i} />
			))}
			<GeminiWindows />
			<VictoryBoxes />
			<Countdown />
			<Locked />
			<Round12 r={0} />
			<Round12 r={1} />
			<Tension />
			<Round3 />
			<Tie />
			<Outro />
			<Subtitles />
			<Sound />
		</AbsoluteFill>
	);
};
