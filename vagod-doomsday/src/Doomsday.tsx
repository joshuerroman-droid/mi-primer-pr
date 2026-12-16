import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {BODY, HEAD} from './fonts';
import {LogoAvatar} from './LogoAvatar';
import {C, ROUNDS, SOURCE, SUBS, T, TEAMS, TeamId, fmt} from './data';
import {BACK, Background, Burst, Camera, EASE, Flash, GlitchText, Overlay, Whip, ci, sceneStyle} from './fx';

const X: Record<TeamId, number> = {chatgpt: 175, gemini: 465, claude: 755};
const pointFrame: Record<TeamId, number> = {gemini: T.r1Point, chatgpt: T.r2Point, claude: T.r3Point};
const HUD_Y = 300;
const HUD_SIZE = 92;
const inHud = (f: number) => (f >= 165 && f < 490) || (f >= 600 && f < T.tie);

// ---------- posición de los avatares a lo largo del video ----------
type Pose = {x: number; y: number; size: number; look: number; op: number};
const introPose = (id: TeamId, f: number, fps: number): Pose => {
	const i = TEAMS.findIndex((t) => t.id === id);
	const s = spring({frame: f - i * 5, fps, config: {damping: 11, stiffness: 120}});
	return {x: X[id], y: 600 + (1 - s) * 700, size: 250, look: Math.sin((f + i * 20) / 25) * 0.3, op: Math.min(1, s * 2)};
};
const hudPose = (id: TeamId): Pose => ({x: X[id] - 40, y: HUD_Y, size: HUD_SIZE, look: 0, op: 1});
const tensionPose = (id: TeamId): Pose =>
	id === 'claude' ? {x: 465, y: 690, size: 400, look: 0, op: 1} : {x: id === 'chatgpt' ? 200 : 730, y: 1030, size: 230, look: id === 'chatgpt' ? 0.9 : -0.9, op: 1};
const outroPose = (id: TeamId, f: number, fps: number): Pose => {
	const i = TEAMS.findIndex((t) => t.id === id);
	const s = spring({frame: f - T.outro - i * 4, fps, config: {damping: 10, stiffness: 110}});
	const fromX = id === 'chatgpt' ? -400 : id === 'claude' ? 1400 : X[id];
	const fromY = id === 'gemini' ? 1900 : 520;
	return {x: fromX + (X[id] - fromX) * s, y: fromY + (520 - fromY) * s, size: 230, look: Math.sin((f + i * 30) / 20) * 0.4, op: 1};
};
const mix = (a: Pose, b: Pose, p: number): Pose => ({
	x: a.x + (b.x - a.x) * p,
	y: a.y + (b.y - a.y) * p,
	size: a.size + (b.size - a.size) * p,
	look: a.look + (b.look - a.look) * p,
	op: a.op + (b.op - a.op) * p,
});

const poseAt = (id: TeamId, f: number, fps: number): Pose | null => {
	if (f >= T.loopBack) return introPose(id, 100, fps);
	if (f < 135) return introPose(id, f, fps);
	if (f < 165) return mix(introPose(id, f, fps), hudPose(id), ci(f, [135, 165], [0, 1], EASE));
	if (f < 490) return hudPose(id);
	if (f < 515) return mix(hudPose(id), tensionPose(id), ci(f, [490, 515], [0, 1], EASE));
	if (f < 590) return tensionPose(id);
	if (f < 610) return mix(tensionPose(id), hudPose(id), ci(f, [590, 610], [0, 1], EASE));
	if (f < T.tie) return hudPose(id);
	if (f < T.outro) return null;
	return outroPose(id, f, fps);
};

const Teams: React.FC = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	return (
		<>
			{TEAMS.map((t, i) => {
				const p = poseAt(t.id, f, fps);
				if (!p) return null;
				const won = f >= pointFrame[t.id] && f < T.powerOff;
				const chargePulse = ci(f, [pointFrame[t.id], pointFrame[t.id] + 4, pointFrame[t.id] + 20], [0, 1, 0.2]) * (f < T.powerOff ? 1 : 0);
				const hold = t.id === 'claude' && f >= T.claudeHoldStart && f < T.claudeHoldEnd ? Math.pow(Math.abs(Math.sin((f - T.claudeHoldStart) / 8)), 4) * 0.6 : 0;
				const power = f >= T.outro ? 1 : ci(f, [T.powerOff, T.powerOff + 8], [1, 0.15]);
				const showNames = f < 135 || f >= T.outro;
				return (
					<div key={t.id} style={{position: 'absolute', left: p.x - p.size / 2, top: p.y - p.size / 2, opacity: p.op}}>
						<LogoAvatar id={t.id} size={p.size} look={p.look} won={won} charge={Math.max(chargePulse, hold)} phase={i * 37} power={power} />
						{showNames && <TeamName id={t.id} size={p.size} f={f} />}
						<Gate id={t.id} size={p.size} />
					</div>
				);
			})}
			<HudBoxes />
		</>
	);
};

const TeamName: React.FC<{id: TeamId; size: number; f: number}> = ({id, size, f}) => {
	const team = TEAMS.find((t) => t.id === id)!;
	let op = 1;
	if (f >= T.loopBack) op = 1;
	else if (f >= T.outro) op = ci(f - T.outro, [10, 18], [0, 1]);
	else op = ci(f, [10, 18], [0, 1]) * ci(f, [125, 135], [1, 0]);
	return (
		<div style={{position: 'absolute', top: size + 10, left: -40, width: size + 80, textAlign: 'center', opacity: op}}>
			<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 34, color: C.white, letterSpacing: 1}}>{team.name}</div>
			<div style={{fontFamily: BODY, fontWeight: 700, fontSize: 17, color: '#b9b4c6', marginTop: 4}}>{team.model}</div>
		</div>
	);
};

// compuertas que se cierran sobre cada avatar
const Gate: React.FC<{id: TeamId; size: number}> = ({id, size}) => {
	const f = useCurrentFrame();
	if (f < T.gatesClose - 4 || f >= 168) return null;
	const i = TEAMS.findIndex((t) => t.id === id);
	const close = ci(f, [T.gatesClose - 4 + i * 2, T.gatesClose + 2 + i * 2], [0, 1], Easing.in(Easing.cubic));
	const fade = ci(f, [150, 168], [1, 0]);
	const half = size * 0.6;
	const panel = (top: boolean): React.CSSProperties => ({
		position: 'absolute',
		left: -size * 0.1,
		width: size * 1.2,
		height: half,
		top: top ? -size * 0.1 - (1 - close) * half * 1.4 : size * 0.5 + (1 - close) * half * 1.4,
		background: `repeating-linear-gradient(135deg, #1b1726 0 16px, #2b2340 16px 32px)`,
		borderBottom: top ? `6px solid ${C.purple}` : undefined,
		borderTop: top ? undefined : `6px solid ${C.purple}`,
		boxShadow: `0 0 30px ${C.purple}`,
		opacity: fade * ci(f, [T.gatesClose - 4 + i * 2, T.gatesClose - 2 + i * 2], [0, 1]),
	});
	return (
		<>
			<div style={panel(true)} />
			<div style={panel(false)} />
			<div style={{position: 'absolute', left: size / 2 - 26, top: size / 2 - 30, opacity: close * fade, scale: `${ci(f, [T.gatesClose + 2, T.gatesClose + 10], [1.8, 1], BACK)}`}}>
				<svg width="52" height="60" viewBox="0 0 34 40">
					<rect x="3" y="17" width="28" height="21" rx="4" fill={C.green} />
					<path d="M9 17 V11 A8 8 0 0 1 25 11 V17" fill="none" stroke={C.green} strokeWidth="4" />
				</svg>
			</div>
		</>
	);
};

const HudBoxes: React.FC = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	if (!inHud(f) && !(f >= 150 && f < 165)) return null;
	const appear = f < 490 ? ci(f, [150, 172], [0, 1], EASE) : ci(f, [600, 615], [0, 1]);
	const off = f >= T.powerOff;
	return (
		<>
			{TEAMS.map((t) => {
				const lit = f >= pointFrame[t.id] + 12;
				const pop = lit ? spring({frame: f - pointFrame[t.id] - 12, fps, config: {damping: 7}}) : 0;
				return (
					<div key={t.id} style={{position: 'absolute', left: X[t.id] + 16, top: HUD_Y - 22, display: 'flex', gap: 10, opacity: appear, translate: `0px ${(1 - appear) * -30}px`}}>
						{[0, 1].map((b) => {
							const on = b === 0 && lit;
							return (
								<div
									key={b}
									style={{
										width: 40,
										height: 44,
										borderRadius: 10,
										border: `3px solid ${on ? C.green : off ? '#2a2733' : C.purple}`,
										background: on ? C.green : '#0b0b0fcc',
										boxShadow: on && !off ? `0 0 ${16 + (1 - pop) * 30}px ${C.green}` : 'none',
										scale: on ? `${1 + (1 - pop) * 0.6}` : '1',
										opacity: off && on ? 0.4 : 1,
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

// ---------- Escena 1: cuenta regresiva ----------
const Intro: React.FC = () => {
	const f = useCurrentFrame();
	const loop = f >= T.loopBack;
	if (f >= T.countdownEnd && !loop) return null;
	const lf = loop ? 0 : f;
	const n = 3 - Math.floor(lf / 30);
	const k = lf % 30;
	const title = 'ELIGE TU EQUIPO';
	const loopOp = loop ? ci(f, [T.loopBack, T.end - 1], [0, 1]) : 1;
	return (
		<AbsoluteFill style={{opacity: loopOp}}>
			<div style={{position: 'absolute', top: 285, left: 40, width: 860, textAlign: 'center', fontFamily: HEAD, fontWeight: 900, fontSize: 62, color: C.white}}>
				{title.split('').map((ch, i) => (
					<span
						key={i}
						style={{
							display: 'inline-block',
							translate: `0px ${loop ? 0 : ci(f, [i * 1.2, i * 1.2 + 8], [-120, 0], BACK)}px`,
							opacity: loop ? 1 : ci(f, [i * 1.2, i * 1.2 + 4], [0, 1]),
							color: i >= 8 ? C.green : C.white,
							whiteSpace: 'pre',
						}}
					>
						{ch}
					</span>
				))}
			</div>
			<div style={{position: 'absolute', top: 870, left: 40, width: 860, height: 420, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
				<svg width="380" height="380" viewBox="0 0 200 200" style={{position: 'absolute'}}>
					<circle cx="100" cy="100" r="90" fill="none" stroke="#ffffff22" strokeWidth="8" />
					<circle
						cx="100"
						cy="100"
						r="90"
						fill="none"
						stroke={C.green}
						strokeWidth="8"
						strokeLinecap="round"
						strokeDasharray={565}
						strokeDashoffset={565 * (k / 30)}
						transform="rotate(-90 100 100)"
					/>
				</svg>
				<GlitchText
					amount={ci(k, [0, 6], [14, 0])}
					style={{
						fontFamily: HEAD,
						fontWeight: 900,
						fontSize: 260,
						color: C.green,
						scale: `${ci(k, [0, 7, 29], [3, 1, 0.85], BACK)}`,
						rotate: `${ci(k, [0, 7], [-25, 0], EASE)}deg`,
						opacity: 1,
						textShadow: `0 0 80px ${C.green}`,
					}}
				>
					{n}
				</GlitchText>
			</div>
		</AbsoluteFill>
	);
};

// ---------- Escena 2: elección bloqueada ----------
const Locked: React.FC = () => {
	const f = useCurrentFrame();
	if (f < T.gatesClose || f >= T.r1) return null;
	const out = ci(f, [T.r1 - 8, T.r1], [1, 0]);
	return (
		<AbsoluteFill style={{opacity: out}}>
			<div
				style={{
					position: 'absolute',
					top: 900,
					left: 40,
					width: 860,
					textAlign: 'center',
					scale: `${ci(f, [T.gatesClose + 3, T.gatesClose + 9], [3.2, 1], Easing.out(Easing.cubic))}`,
					rotate: `${ci(f, [T.gatesClose + 3, T.gatesClose + 9], [-20, -5])}deg`,
					opacity: ci(f, [T.gatesClose + 3, T.gatesClose + 5], [0, 1]),
				}}
			>
				<div style={{display: 'inline-block', fontFamily: HEAD, fontWeight: 900, fontSize: 76, lineHeight: 1.05, color: C.white, border: `8px solid ${C.green}`, padding: '20px 36px', borderRadius: 18, boxShadow: `0 0 40px ${C.green}88`}}>
					ELECCIÓN
					<br />
					<span style={{color: C.green}}>BLOQUEADA</span>
				</div>
			</div>
			<div style={{position: 'absolute', top: 1180, left: 40, width: 860, textAlign: 'center', fontFamily: HEAD, fontWeight: 900, fontSize: 40, color: C.white}}>
				{'2 VICTORIAS PARA SOBREVIVIR'.split(' ').map((w, i) => (
					<span key={i} style={{display: 'inline-block', marginRight: 14, scale: `${ci(f, [118 + i * 4, 126 + i * 4], [0, 1], BACK)}`, color: i === 0 ? C.green : C.white}}>
						{w}
					</span>
				))}
			</div>
		</AbsoluteFill>
	);
};

// ---------- Rondas ----------
const RoundTitle: React.FC<{r: number; start: number}> = ({r, start}) => {
	const f = useCurrentFrame();
	const round = ROUNDS[r];
	const big = r === 2;
	return (
		<div style={{position: 'absolute', top: 390, left: 40, width: 870}}>
			<GlitchText
				amount={ci(f, [start, start + 8], [18, 0])}
				style={{
					fontFamily: HEAD,
					fontWeight: 900,
					fontSize: big ? 58 : 40,
					color: C.green,
					letterSpacing: 4,
					translate: `${ci(f, [start, start + 10], [-300, 0], EASE)}px 0px`,
					rotate: big ? `${Math.sin(f * 2.3) * ci(f, [start, start + 30], [3, 0])}deg` : '0deg',
				}}
			>
				{round.label}
			</GlitchText>
			<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: big ? 54 : 62, lineHeight: 1.08, color: C.white, marginTop: 10}}>
				{round.title.split(' ').map((w, i) => (
					<span
						key={i}
						style={{
							display: 'inline-block',
							marginRight: 16,
							translate: `0px ${ci(f, [start + 6 + i * 3, start + 14 + i * 3], [80, 0], BACK)}px`,
							opacity: ci(f, [start + 6 + i * 3, start + 10 + i * 3], [0, 1]),
							rotate: `${ci(f, [start + 6 + i * 3, start + 14 + i * 3], [12, 0])}deg`,
						}}
					>
						{w}
					</span>
				))}
			</div>
			<div style={{fontFamily: BODY, fontWeight: 800, fontSize: 28, color: '#c8c2d6', marginTop: 14}}>
				{round.bench.slice(0, Math.floor(ci(f, [start + 18, start + 40], [0, round.bench.length])))}
				<span style={{opacity: f % 10 < 5 ? 1 : 0, color: C.green}}>▌</span>
			</div>
		</div>
	);
};

const Row: React.FC<{
	id: TeamId;
	y: number;
	fill: number; // 0..100
	label: string;
	win: boolean;
	focus?: number;
	dim?: number;
	shine: number;
}> = ({id, y, fill, label, win, focus = 0, dim = 0, shine}) => {
	const team = TEAMS.find((t) => t.id === id)!;
	return (
		<div style={{position: 'absolute', left: 40, top: y, width: 860, scale: `${1 + focus * 0.12 + (win ? 0.04 : 0)}`, opacity: 1 - dim * 0.65, transformOrigin: 'left center'}}>
			<div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end'}}>
				<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 36, color: win ? C.green : C.white}}>{team.name}</div>
				<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 52, color: win ? C.green : C.white, textShadow: win ? `0 0 30px ${C.green}` : 'none'}}>{label}</div>
			</div>
			<div style={{marginTop: 8, height: 50, borderRadius: 14, background: '#1c1828', border: '2px solid #2e2843', position: 'relative', overflow: 'hidden'}}>
				<div
					style={{
						position: 'absolute',
						left: 0,
						top: 0,
						bottom: 0,
						width: `${fill}%`,
						borderRadius: 12,
						background: win ? C.green : `linear-gradient(90deg, ${C.purple}, #b086ff)`,
						boxShadow: win ? `0 0 30px ${C.green}` : `0 0 20px ${C.purple}`,
						overflow: 'hidden',
					}}
				>
					<div style={{position: 'absolute', top: 0, bottom: 0, left: `${shine}%`, width: '25%', background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.55), transparent)', rotate: '15deg'}} />
				</div>
			</div>
		</div>
	);
};

const ROW_Y = [740, 880, 1020];

const Round12: React.FC<{r: 0 | 1}> = ({r}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const start = r === 0 ? T.r1 : T.r2;
	const end = r === 0 ? T.r2 : T.tension;
	const point = r === 0 ? T.r1Point : T.r2Point;
	if (f < start - 2 || f >= end) return null;
	const round = ROUNDS[r];
	const ids = TEAMS.map((t) => t.id);
	const sorted = [...ids].sort((a, b) => round.scores[b] - round.scores[a]);
	const winnerY = ROW_Y[r === 1 ? 0 : ids.indexOf(round.winner)];
	return (
		<AbsoluteFill style={sceneStyle(f, start, end)}>
			<RoundTitle r={r} start={start} />
			{ids.map((id, i) => {
				const grow = ci(f, [start + 22 + i * 5, start + 70 + i * 5], [0, 1], Easing.out(Easing.cubic));
				const v = round.scores[id] * grow;
				const sw = r === 1 ? spring({frame: f - (start + 80), fps, config: {damping: 13}}) : 0;
				const y = ROW_Y[i] + (ROW_Y[sorted.indexOf(id)] - ROW_Y[i]) * sw;
				const win = f >= point && id === round.winner;
				return <Row key={id} id={id} y={y} fill={v} label={fmt(v)} win={win} shine={((f * 4 + i * 30) % 200) - 50} />;
			})}
			{r === 0 && <AppLinks start={start} />}
			<Plus1 at={point} fromY={winnerY} team={round.winner} />
			<Burst at={point} x={760} y={winnerY + 40} />
			<div style={{position: 'absolute', top: 1180, left: 40, fontFamily: BODY, fontWeight: 600, fontSize: 21, color: '#8a8499'}}>{SOURCE}</div>
		</AbsoluteFill>
	);
};

// "+1" que vuela de la fila ganadora al marcador
const Plus1: React.FC<{at: number; fromY: number; team: TeamId}> = ({at, fromY, team}) => {
	const f = useCurrentFrame();
	const t = f - at;
	if (t < 0 || t > 16) return null;
	const p = ci(t, [4, 13], [0, 1], Easing.in(Easing.cubic));
	const x = 600 + (X[team] + 36 - 600) * p;
	const y = fromY - 30 + (HUD_Y - 30 - (fromY - 30)) * p;
	return (
		<div
			style={{
				position: 'absolute',
				left: x - 80,
				top: y,
				fontFamily: HEAD,
				fontWeight: 900,
				fontSize: 110,
				color: C.green,
				textShadow: `0 0 40px ${C.green}`,
				scale: `${ci(t, [0, 4, 13], [2.5, 1.2, 0.3], BACK)}`,
				opacity: ci(t, [12, 16], [1, 0]),
			}}
		>
			+1
		</div>
	);
};

// Ronda 1: tres apps que se enlazan
const AppLinks: React.FC<{start: number}> = ({start}) => {
	const f = useCurrentFrame();
	const p = ci(f, [start + 30, start + 80], [0, 1]);
	const pts = [140, 465, 790];
	const labels = ['CORREO', 'HOJA', 'CHAT'];
	return (
		<svg width={1080} height={160} style={{position: 'absolute', top: 1210, left: 0}}>
			<line x1={pts[0]} y1={60} x2={pts[0] + (pts[2] - pts[0]) * p} y2={60} stroke={C.green} strokeWidth="4" strokeDasharray="14 10" strokeDashoffset={-f * 3} />
			<circle cx={pts[0] + (pts[2] - pts[0]) * ((f * 0.03) % 1)} cy={60} r="8" fill={C.green} opacity={p > 0.9 ? 1 : 0} />
			{pts.map((x, i) => {
				const s = ci(f, [start + 26 + i * 8, start + 36 + i * 8], [0, 1], BACK);
				return (
					<g key={i} transform={`translate(${x} 60) scale(${s}) rotate(${Math.sin(f / 10 + i) * 4})`}>
						<rect x={-70} y={-38} width={140} height={76} rx={12} fill={C.black} stroke={C.white} strokeWidth="3" />
						<rect x={-70} y={-38} width={140} height={18} rx={8} fill={C.purple} />
						<text x={0} y={22} textAnchor="middle" fontFamily={BODY} fontWeight={800} fontSize={20} fill={C.white}>
							{labels[i]}
						</text>
					</g>
				);
			})}
		</svg>
	);
};

// ---------- Escena de tensión ----------
const Tension: React.FC = () => {
	const f = useCurrentFrame();
	if (f < T.tension || f >= T.r3) return null;
	const typed = 'SI GANA CLAUDE…';
	const n = Math.floor(ci(f, [T.tension + 40, T.tension + 70], [0, typed.length]));
	const out = ci(f, [T.r3 - 8, T.r3], [1, 0]);
	return (
		<AbsoluteFill style={{opacity: out}}>
			<div style={{position: 'absolute', top: 290, left: 40, width: 860, textAlign: 'center', opacity: ci(f, [T.tension + 5, T.tension + 15], [0, 1])}}>
				<div style={{fontFamily: BODY, fontWeight: 800, fontSize: 26, color: '#b9b4c6', letterSpacing: 6}}>MARCADOR</div>
				<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 36, color: C.white, marginTop: 8, whiteSpace: 'nowrap'}}>
					CHATGPT <span style={{color: C.green}}>1</span> · GEMINI <span style={{color: C.green}}>1</span> · CLAUDE <span style={{color: '#8a8499'}}>0</span>
				</div>
			</div>
			<div style={{position: 'absolute', top: 1080, left: 40, width: 860, textAlign: 'center'}}>
				<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 58, color: C.white}}>
					{typed.slice(0, n)}
					<span style={{opacity: f % 12 < 6 ? 1 : 0, color: C.green}}>▌</span>
				</div>
				<div
					style={{
						fontFamily: HEAD,
						fontWeight: 900,
						fontSize: 72,
						color: C.green,
						marginTop: 6,
						scale: `${ci(f, [T.tick, T.tick + 6], [2.2, 1], BACK)}`,
						opacity: ci(f, [T.tick, T.tick + 2], [0, 1]),
						textShadow: `0 0 40px ${C.green}`,
					}}
				>
					1 · 1 · 1
				</div>
			</div>
		</AbsoluteFill>
	);
};

// ---------- Ronda final ----------
const claudeCount = (f: number) => {
	if (f < T.r3 + 60) return 0;
	if (f < T.claudeHoldStart) return Math.round(ci(f, [T.r3 + 60, T.claudeHoldStart], [0, 746], Easing.out(Easing.quad)));
	if (f < T.claudeHoldEnd) return 746;
	return Math.round(ci(f, [T.claudeHoldEnd, T.claudeHoldEnd + 5, T.reveal - 5], [746, 747, 802]));
};

const Round3: React.FC = () => {
	const f = useCurrentFrame();
	if (f < T.r3 - 2 || f >= T.tie) return null;
	const round = ROUNDS[2];
	const gem = Math.round(ci(f, [T.r3 + 20, T.r3 + 42], [0, 713], Easing.out(Easing.quad)));
	const gpt = Math.round(ci(f, [T.r3 + 40, T.r3 + 62], [0, 746], Easing.out(Easing.quad)));
	const cla = claudeCount(f);
	const revealed = f >= T.reveal;
	const focus = ci(f, [T.r3 + 62, T.claudeHoldStart], [0, 1], EASE) * ci(f, [T.reveal, T.reveal + 8], [1, 0.3]);
	const hold = f >= T.claudeHoldStart && f < T.claudeHoldEnd;
	const beat = hold ? Math.pow(Math.abs(Math.sin((f - T.claudeHoldStart) / 8)), 6) : 0;
	// apagado tipo televisor viejo
	const off = ci(f, [T.powerOff, T.powerOff + 9], [0, 1], Easing.in(Easing.cubic));
	const enter = sceneStyle(f, T.r3, T.tie + 30, 'zoom');
	const rows: {id: TeamId; n: number; start: number}[] = [
		{id: 'gemini', n: gem, start: T.r3 + 20},
		{id: 'chatgpt', n: gpt, start: T.r3 + 40},
		{id: 'claude', n: cla, start: T.r3 + 60},
	];
	return (
		<AbsoluteFill style={{...enter, transform: off > 0 ? `scale(${1 + off * 0.25}, ${1 - off * 0.985})` : undefined, filter: off > 0 ? `brightness(${1 + off * 3})` : enter.filter}}>
			<RoundTitle r={2} start={T.r3} />
			{rows.map((r, i) => {
				const win = f >= T.r3Point && r.id === 'claude';
				const label = revealed ? fmt(round.scores[r.id]) : `${r.n}`;
				const isC = r.id === 'claude';
				return (
					<div key={r.id} style={{position: 'absolute', inset: 0, opacity: ci(f, [r.start, r.start + 4], [0, 1]), translate: `${ci(f, [r.start, r.start + 10], [500, 0], EASE)}px 0px`}}>
						<Row
							id={r.id}
							y={ROW_Y[i] - (isC ? focus * 40 : 0)}
							fill={r.n / 10}
							label={label}
							win={win}
							focus={isC ? focus * 0.7 + beat * 0.08 : 0}
							dim={isC ? 0 : focus}
							shine={((f * 5 + i * 30) % 200) - 50}
						/>
					</div>
				);
			})}
			{hold && (
				<div style={{position: 'absolute', top: ROW_Y[2] + 110, left: 40, width: 860, textAlign: 'center', fontFamily: HEAD, fontWeight: 900, fontSize: 40, color: C.green, opacity: f % 10 < 5 ? 1 : 0.25}}>
					¿SUPERA EL 746?
				</div>
			)}
			<Burst at={T.claudeHoldEnd + 5} x={820} y={ROW_Y[2]} color={C.white} />
			<Burst at={T.r3Point} x={760} y={ROW_Y[2] + 20} />
			<div style={{position: 'absolute', top: 1180, left: 40, fontFamily: BODY, fontWeight: 600, fontSize: 21, color: '#8a8499'}}>
				{revealed ? SOURCE : 'Aciertos sobre 1 000 · sin herramientas'}
			</div>
		</AbsoluteFill>
	);
};

// ---------- Empate ----------
const Tie: React.FC = () => {
	const f = useCurrentFrame();
	if (f < T.tie || f >= T.outro) return null;
	const sub = f - T.tieHits[2];
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			<div style={{position: 'absolute', top: 640, left: 0, width: 940, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 10}}>
				{T.tieHits.map((h, i) => {
					const t = f - h;
					return (
						<React.Fragment key={i}>
							<GlitchText
								amount={ci(t, [0, 6], [20, 0])}
								style={{
									fontFamily: HEAD,
									fontWeight: 900,
									fontSize: 230,
									color: C.white,
									scale: `${ci(t, [0, 6], [4, 1], BACK)}`,
									rotate: `${ci(t, [0, 6], [i % 2 ? 30 : -30, 0])}deg`,
									opacity: t >= 0 ? 1 : 0,
								}}
							>
								1
							</GlitchText>
							{i < 2 && <div style={{width: 70, height: 22, background: C.purple, scale: `${ci(t, [2, 8], [0, 1], BACK)} 1`, boxShadow: `0 0 30px ${C.purple}`}} />}
						</React.Fragment>
					);
				})}
			</div>
			<div style={{position: 'absolute', top: 980, left: 0, width: 940, textAlign: 'center'}}>
				<GlitchText
					amount={sub >= 0 ? Math.abs(Math.sin(f * 1.7)) * 10 * ci(sub, [0, 4], [1, 0.3]) : 0}
					style={{fontFamily: HEAD, fontWeight: 900, fontSize: 74, color: C.green, opacity: ci(sub, [0, 3], [0, 1]), scale: `${ci(sub, [0, 5], [1.6, 1], BACK)}`, letterSpacing: 2}}
				>
					NADIE SOBREVIVE
				</GlitchText>
			</div>
		</AbsoluteFill>
	);
};

// ---------- Cierre ----------
const Outro: React.FC = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	if (f < T.outro || f >= T.loopBack) return null;
	const l = f - T.outro;
	const out = ci(f, [T.loopBack - 6, T.loopBack], [1, 0]);
	const logoIn = spring({frame: l - 18, fps, config: {damping: 9, stiffness: 90}});
	return (
		<AbsoluteFill style={{opacity: out}}>
			<div style={{position: 'absolute', top: 290, left: 40, width: 860, textAlign: 'center'}}>
				<GlitchText amount={ci(l, [0, 6], [16, 0])} style={{fontFamily: HEAD, fontWeight: 900, fontSize: 46, color: C.white, letterSpacing: 8, scale: `${ci(l, [0, 6], [2, 1], BACK)}`}}>
					REVANCHA
				</GlitchText>
			</div>
			<div style={{position: 'absolute', top: 820, left: 40, width: 860, textAlign: 'center', fontFamily: HEAD, fontWeight: 900, fontSize: 84, lineHeight: 1.05, color: C.green, textShadow: `0 0 40px ${C.green}88`}}>
				{['TU', 'EQUIPO', '+', '¿QUIÉN?'].map((w, i) => (
					<span key={i} style={{display: 'inline-block', marginRight: 18, scale: `${ci(l, [6 + i * 4, 14 + i * 4], [0, 1], BACK)}`, rotate: `${ci(l, [6 + i * 4, 14 + i * 4], [-20, 0])}deg`, color: i === 2 ? C.white : C.green}}>
						{w}
					</span>
				))}
			</div>
			<div style={{position: 'absolute', top: 1030, left: 470 - 150, width: 300, height: 300}}>
				<div style={{position: 'absolute', inset: -40, borderRadius: '50%', background: `radial-gradient(circle, ${C.purple}88, transparent 65%)`, scale: `${0.8 + Math.sin(l / 5) * 0.08}`}} />
				<Img src={staticFile('vg-logo.jpg')} style={{width: 300, height: 300, mixBlendMode: 'screen', scale: `${logoIn}`, rotate: `${(1 - logoIn) * -360}deg`}} />
			</div>
		</AbsoluteFill>
	);
};

// ---------- Subtítulos palabra por palabra ----------
const Subtitles: React.FC = () => {
	const f = useCurrentFrame();
	const s = SUBS.find((x) => f >= x.from && f <= x.to);
	if (!s) return null;
	const words = s.text.split(' ');
	const span = Math.max(1, s.to - s.from - 15);
	const per = span / words.length;
	const op = ci(f, [s.to - 3, s.to], [1, 0]);
	return (
		<div style={{position: 'absolute', top: 1340, left: 40, width: 860, textAlign: 'center', opacity: op, lineHeight: 1.25}}>
			{words.map((w, i) => {
				const at = s.from + i * per;
				const active = f >= at && f < at + per + 2;
				return (
					<span
						key={i}
						style={{
							display: 'inline-block',
							marginRight: 10,
							fontFamily: HEAD,
							fontWeight: 900,
							fontSize: 36,
							color: active ? C.green : C.white,
							WebkitTextStroke: '6px #000',
							paintOrder: 'stroke fill',
							scale: `${ci(f, [at, at + 4], [0.4, 1], BACK) * (active ? 1.12 : 1)}`,
							opacity: ci(f, [at, at + 2], [0, 1]),
						}}
					>
						{w}
					</span>
				);
			})}
		</div>
	);
};

// ---------- Audio ----------
const Sfx: React.FC<{at: number; src: string; vol?: number; dur?: number}> = ({at, src, vol = 1, dur}) => (
	<Sequence from={at} durationInFrames={dur} layout="none">
		<Audio src={staticFile(`audio/${src}`)} volume={vol} />
	</Sequence>
);

const Sound: React.FC = () => (
	<>
		<Audio src={staticFile('audio/music.wav')} volume={0.5} />
		<Sfx at={0} src="vo01.mp3" />
		<Sfx at={T.tie} src="vo08.mp3" />
		<Sfx at={0} src="whoosh.wav" vol={0.5} />
		<Sfx at={0} src="tick.wav" vol={0.7} />
		<Sfx at={30} src="tick.wav" vol={0.7} />
		<Sfx at={60} src="tick.wav" vol={0.7} />
		<Sfx at={T.gatesClose} src="slam.wav" vol={0.9} />
		<Sfx at={T.r1 - 6} src="whoosh.wav" vol={0.6} />
		<Sfx at={T.r1Point} src="chime.wav" vol={0.6} />
		<Sfx at={T.r2 - 6} src="whoosh.wav" vol={0.6} />
		<Sfx at={T.r2Point} src="chime.wav" vol={0.6} />
		<Sfx at={T.tick} src="tick.wav" vol={1} />
		<Sfx at={T.r3} src="hit.wav" vol={0.6} />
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
	const f = useCurrentFrame();
	const tie = f >= T.tie && f < T.outro;
	const dark = tie ? 1 : ci(f, [T.tension, T.tension + 20], [0, 0.45]) * ci(f, [T.r3 - 10, T.r3], [1, 0]);
	return (
		<AbsoluteFill style={{backgroundColor: C.black, overflow: 'hidden'}}>
			<Camera>
				<Background dark={dark} />
				<Intro />
				<Locked />
				<Round12 r={0} />
				<Round12 r={1} />
				<Tension />
				<Round3 />
				<Tie />
				<Outro />
				<Teams />
			</Camera>
			<Whip at={T.r1} />
			<Whip at={T.r2} />
			<Whip at={T.outro} />
			<Overlay />
			<Flash />
			<Subtitles />
			<Sound />
		</AbsoluteFill>
	);
};
