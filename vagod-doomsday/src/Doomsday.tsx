import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {BODY, HEAD} from './fonts';
import {Logo, LogoAvatar} from './LogoAvatar';
import {C, ROUNDS, SOURCE, SUBS, T, TEAMS, TeamId, VO, fmt} from './data';
import {BACK, Background, Burst, Camera, EASE, GlitchText, WinGlow, Whip, ci, sceneStyle} from './fx';

// ---------- Rejilla: todo gira alrededor del eje central (540) ----------
const CX = 540;
const COL: Record<TeamId, number> = {chatgpt: 270, gemini: 540, claude: 810};
const pointFrame: Record<TeamId, number> = {gemini: T.r1Point, chatgpt: T.r2Point, claude: T.r3Point};
const HUD_Y = 318;
const HUD_SIZE = 104;
const PIPS_Y = HUD_Y + 64;
const SKEW = 'skewX(-7deg)';
const MUTED = '#a59fb4';

const centered = (top: number, width = 860): React.CSSProperties => ({position: 'absolute', top, left: CX - width / 2, width, textAlign: 'center'});

// ---------- Poses de los avatares ----------
type Pose = {x: number; y: number; size: number; look: number; op: number};
const INTRO_Y = 690;
const introPose = (id: TeamId): Pose => ({x: COL[id], y: INTRO_Y, size: 236, look: 0, op: 1});
const hudPose = (id: TeamId): Pose => ({x: COL[id], y: HUD_Y, size: HUD_SIZE, look: 0, op: 1});
const tensionPose = (id: TeamId): Pose =>
	id === 'claude' ? {x: CX, y: 700, size: 360, look: 0, op: 1} : {x: id === 'chatgpt' ? 250 : 830, y: 1050, size: 186, look: id === 'chatgpt' ? 0.9 : -0.9, op: 1};
const outroPose = (id: TeamId): Pose => ({x: COL[id], y: 610, size: 204, look: 0, op: 1});
const mix = (a: Pose, b: Pose, p: number): Pose => ({
	x: a.x + (b.x - a.x) * p,
	y: a.y + (b.y - a.y) * p,
	size: a.size + (b.size - a.size) * p,
	look: a.look + (b.look - a.look) * p,
	op: a.op + (b.op - a.op) * p,
});

const poseAt = (id: TeamId, f: number, fps: number): Pose | null => {
	if (f < 150) return introPose(id);
	if (f < 178) return mix(introPose(id), hudPose(id), ci(f, [150, 178], [0, 1], EASE));
	if (f < T.tension) return hudPose(id);
	if (f < T.tension + 25) return mix(hudPose(id), tensionPose(id), ci(f, [T.tension, T.tension + 25], [0, 1], EASE));
	if (f < T.r3 - 20) return tensionPose(id);
	if (f < T.r3) return mix(tensionPose(id), hudPose(id), ci(f, [T.r3 - 20, T.r3], [0, 1], EASE));
	if (f < T.tie) return hudPose(id);
	if (f < T.outro) return null;
	const i = TEAMS.findIndex((t) => t.id === id);
	const s = spring({frame: f - T.outro - 4 - i * 4, fps, config: {damping: 13, stiffness: 120}});
	const from = {...outroPose(id), y: 1300, op: 0};
	const out = mix(from, outroPose(id), s);
	if (f < T.loopBack) return out;
	return mix(out, introPose(id), ci(f, [T.loopBack, T.end - 1], [0, 1], EASE));
};

// ---------- Avatares y nombres ----------
const Teams: React.FC = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	return (
		<>
			{TEAMS.map((t, i) => {
				const p = poseAt(t.id, f, fps);
				if (!p) return null;
				const pf = pointFrame[t.id];
				const won = f >= pf && f < T.powerOff;
				const charge = Math.max(
					ci(f, [pf, pf + 4, pf + 24], [0, 1, 0]),
					t.id === 'claude' && f >= T.claudeHoldStart && f < T.claudeHoldEnd ? Math.pow(Math.abs(Math.sin((f - T.claudeHoldStart) / 9)), 4) * 0.5 : 0,
				);
				const power = f >= T.outro ? 1 : ci(f, [T.powerOff, T.powerOff + 8], [1, 0.15]);
				const nameOp = f < 150 ? ci(f, [140, 150], [1, 0]) : f >= T.outro ? (f < T.loopBack ? ci(f, [T.outro + 14, T.outro + 22], [0, 1]) : 1) : 0;
				return (
					<div key={t.id} style={{position: 'absolute', left: p.x - p.size / 2, top: p.y - p.size / 2, width: p.size, height: p.size, opacity: p.op}}>
						<LogoAvatar id={t.id} size={p.size} look={p.look} won={won} charge={charge} phase={i * 41} power={power} />
						{nameOp > 0 && (
							<div style={{position: 'absolute', top: p.size + 12, left: p.size / 2 - 150, width: 300, textAlign: 'center', opacity: nameOp}}>
								<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 32, color: C.white, transform: SKEW}}>{t.name}</div>
								<div style={{fontFamily: BODY, fontWeight: 700, fontSize: 19, color: MUTED, marginTop: 6}}>{t.model}</div>
							</div>
						)}
						<Gate size={p.size} i={i} />
					</div>
				);
			})}
			<HudPips />
		</>
	);
};

// Compuertas que se cierran sobre cada avatar (elección bloqueada)
const Gate: React.FC<{size: number; i: number}> = ({size, i}) => {
	const f = useCurrentFrame();
	const a = T.gatesClose - 3 + i * 2;
	if (f < a || f >= 156) return null;
	const close = ci(f, [a, a + 5], [0, 1], Easing.in(Easing.cubic));
	const fade = ci(f, [144, 156], [1, 0]);
	const h = size * 0.56;
	const panel = (top: boolean): React.CSSProperties => ({
		position: 'absolute',
		left: -size * 0.06,
		width: size * 1.12,
		height: h,
		top: top ? -size * 0.06 - (1 - close) * h : size * 0.5 + (1 - close) * h,
		background: `repeating-linear-gradient(-45deg, #1a1426 0 14px, #241b36 14px 28px)`,
		[top ? 'borderBottom' : 'borderTop']: `5px solid ${C.purple}`,
		boxShadow: `0 0 26px ${C.purple}aa`,
		borderRadius: top ? '18px 18px 0 0' : '0 0 18px 18px',
	});
	return (
		<div style={{position: 'absolute', inset: 0, opacity: fade, clipPath: 'inset(-40px -40px -40px -40px)'}}>
			<div style={panel(true)} />
			<div style={panel(false)} />
			<div style={{position: 'absolute', left: size / 2 - 28, top: size / 2 - 34, scale: `${ci(f, [a + 5, a + 11], [0, 1], BACK)}`}}>
				<svg width="56" height="66" viewBox="0 0 34 40">
					<rect x="3" y="17" width="28" height="21" rx="5" fill={C.white} />
					<path d="M9 17 V11 A8 8 0 0 1 25 11 V17" fill="none" stroke={C.white} strokeWidth="4" />
					<circle cx="17" cy="27" r="3" fill={C.purple} />
				</svg>
			</div>
		</div>
	);
};

// Casillas de victoria bajo cada avatar del marcador
const HudPips: React.FC = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const visible = (f >= 160 && f < T.tension + 10) || (f >= T.r3 - 10 && f < T.tie);
	if (!visible) return null;
	const op = f < T.tension ? ci(f, [160, 178], [0, 1]) * ci(f, [T.tension, T.tension + 10], [1, 0]) : ci(f, [T.r3 - 10, T.r3], [0, 1]);
	const off = f >= T.powerOff;
	return (
		<>
			{TEAMS.map((t) => {
				const lit = f >= pointFrame[t.id] + 10;
				const pop = lit ? spring({frame: f - pointFrame[t.id] - 10, fps, config: {damping: 8}}) : 0;
				return (
					<div key={t.id} style={{position: 'absolute', left: COL[t.id] - 42, top: PIPS_Y, width: 84, display: 'flex', gap: 10, justifyContent: 'center', opacity: op}}>
						{[0, 1].map((b) => {
							const on = b === 0 && lit;
							return (
								<div
									key={b}
									style={{
										width: 34,
										height: 12,
										borderRadius: 6,
										background: on ? (off ? '#3a3a3a' : C.green) : '#ffffff1f',
										border: on ? 'none' : `2px solid ${C.purple}99`,
										boxShadow: on && !off ? `0 0 ${14 + (1 - pop) * 24}px ${C.green}` : 'none',
										scale: on ? `${1 + (1 - pop) * 0.8}` : '1',
										transform: SKEW,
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

// ---------- Etiqueta superior ----------
const TopTag: React.FC = () => {
	const f = useCurrentFrame();
	const op = f < T.r1 ? ci(f, [140, 156], [1, 0]) : f >= T.loopBack ? ci(f, [T.loopBack, T.end - 1], [0, 1]) : 0;
	if (op <= 0) return null;
	return (
		<div style={{...centered(262), opacity: op}}>
			<div style={{display: 'inline-flex', alignItems: 'center', gap: 12, padding: '10px 26px', borderRadius: 40, border: `2px solid ${C.purple}`, background: '#140f22cc', boxShadow: `0 0 24px ${C.purple}66`}}>
				<span style={{width: 10, height: 10, borderRadius: 5, background: '#ff3b5c', opacity: f % 30 < 18 ? 1 : 0.25}} />
				<span style={{fontFamily: BODY, fontWeight: 800, fontSize: 24, letterSpacing: 4, color: C.white}}>DOOMSDAY · EDICIÓN IA</span>
			</div>
		</div>
	);
};

// ---------- Escena 1: elige tu equipo + cuenta regresiva ----------
const Intro: React.FC = () => {
	const f = useCurrentFrame();
	const loop = f >= T.loopBack;
	if (f >= T.countdownEnd && !loop) return null;
	const op = loop ? ci(f, [T.loopBack, T.end - 1], [0, 1]) : ci(f, [T.countdownEnd - 6, T.countdownEnd], [1, 0]);
	const lf = loop ? 0 : f;
	const n = 3 - Math.floor(lf / 30);
	const k = lf % 30;
	return (
		<AbsoluteFill style={{opacity: op}}>
			<div style={{...centered(372), fontFamily: HEAD, fontWeight: 900, fontSize: 78, color: C.white, transform: SKEW, textShadow: `0 0 30px ${C.purple}`}}>
				ELIGE TU EQUIPO
			</div>
			<div style={{position: 'absolute', left: CX - 140, top: 1000, width: 280, height: 280, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
				<svg width="280" height="280" viewBox="0 0 200 200" style={{position: 'absolute', inset: 0}}>
					<circle cx="100" cy="100" r="90" fill="#0b0b0fcc" stroke="#ffffff1c" strokeWidth="7" />
					<circle cx="100" cy="100" r="90" fill="none" stroke={C.purple} strokeWidth="7" strokeLinecap="round" strokeDasharray={565} strokeDashoffset={565 * (k / 30)} transform="rotate(-90 100 100)" style={{filter: `drop-shadow(0 0 8px ${C.purple})`}} />
				</svg>
				<div
					style={{
						fontFamily: HEAD,
						fontWeight: 900,
						fontSize: 150,
						color: C.white,
						scale: `${loop ? 1 : ci(k, [0, 6], [1.5, 1], BACK)}`,
						textShadow: `0 0 40px ${C.purple}`,
						transform: SKEW,
						marginTop: -8,
					}}
				>
					{n}
				</div>
			</div>
		</AbsoluteFill>
	);
};

// ---------- Escena 2: elección bloqueada ----------
const Locked: React.FC = () => {
	const f = useCurrentFrame();
	if (f < T.gatesClose || f >= T.r1) return null;
	const out = ci(f, [T.r1 - 8, T.r1], [1, 0]);
	const s = ci(f, [T.gatesClose + 3, T.gatesClose + 9], [2.4, 1], Easing.out(Easing.cubic));
	return (
		<AbsoluteFill style={{opacity: out}}>
			<div style={{...centered(1000), opacity: ci(f, [T.gatesClose + 3, T.gatesClose + 5], [0, 1]), scale: `${s}`, rotate: '-4deg'}}>
				<div
					style={{
						display: 'inline-block',
						fontFamily: HEAD,
						fontWeight: 900,
						fontSize: 64,
						lineHeight: 1.05,
						color: C.white,
						padding: '22px 40px',
						borderRadius: 16,
						border: `6px solid ${C.white}`,
						background: C.purple,
						boxShadow: `0 0 50px ${C.purple}`,
						transform: SKEW,
					}}
				>
					ELECCIÓN
					<br />
					BLOQUEADA
				</div>
			</div>
			<div style={{...centered(1250), fontFamily: HEAD, fontWeight: 700, fontSize: 34, color: C.white}}>
				{['2', 'VICTORIAS', 'PARA', 'SOBREVIVIR'].map((w, i) => (
					<span key={i} style={{display: 'inline-block', margin: '0 8px', opacity: ci(f, [128 + i * 4, 132 + i * 4], [0, 1]), translate: `0px ${ci(f, [128 + i * 4, 136 + i * 4], [30, 0], EASE)}px`, color: i === 0 ? '#b48cff' : C.white}}>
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
	return (
		<>
			<div style={{...centered(460), opacity: ci(f, [start, start + 6], [0, 1]), scale: `${ci(f, [start, start + 8], [0.6, 1], BACK)}`}}>
				<span style={{display: 'inline-block', padding: '8px 24px', borderRadius: 10, background: C.purple, fontFamily: HEAD, fontWeight: 900, fontSize: 28, letterSpacing: 3, color: C.white, transform: SKEW, boxShadow: `0 0 24px ${C.purple}`}}>
					{round.label}
				</span>
			</div>
			<div style={{...centered(530, 900), fontFamily: HEAD, fontWeight: 900, fontSize: r === 2 ? 54 : 58, lineHeight: 1.1, color: C.white, transform: SKEW}}>
				{round.title.split(' ').map((w, i) => (
					<span
						key={i}
						style={{
							display: 'inline-block',
							margin: '0 9px',
							opacity: ci(f, [start + 5 + i * 2, start + 9 + i * 2], [0, 1]),
							translate: `0px ${ci(f, [start + 5 + i * 2, start + 13 + i * 2], [50, 0], EASE)}px`,
						}}
					>
						{w}
					</span>
				))}
			</div>
			<div style={{...centered(r === 2 ? 680 : 690), fontFamily: BODY, fontWeight: 700, fontSize: 27, color: MUTED, opacity: ci(f, [start + 18, start + 26], [0, 1])}}>
				{round.bench}
			</div>
		</>
	);
};

const ROW_Y = [790, 930, 1070];
const ROW_W = 840;

const Row: React.FC<{id: TeamId; y: number; fill: number; label: string; win: boolean; focus?: number; dim?: number; enter: number}> = ({id, y, fill, label, win, focus = 0, dim = 0, enter}) => {
	const f = useCurrentFrame();
	const team = TEAMS.find((t) => t.id === id)!;
	const shine = ((f * 3) % 160) - 30;
	return (
		<div
			style={{
				position: 'absolute',
				left: CX - ROW_W / 2,
				top: y,
				width: ROW_W,
				height: 110,
				opacity: enter * (1 - dim * 0.6),
				translate: `${(1 - enter) * 120}px 0px`,
				scale: `${1 + focus * 0.06}`,
			}}
		>
			<div style={{display: 'flex', alignItems: 'center', gap: 18}}>
				<div
					style={{
						width: 62,
						height: 62,
						borderRadius: 31,
						background: '#14101f',
						border: `3px solid ${win ? C.green : C.purple}`,
						display: 'flex',
						alignItems: 'center',
						justifyContent: 'center',
						boxShadow: win ? `0 0 20px ${C.green}` : `0 0 14px ${C.purple}88`,
						flexShrink: 0,
					}}
				>
					<Logo id={id} size={34} uid={`row${id}${y}`} />
				</div>
				<div style={{flex: 1}}>
					<div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
						<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 30, color: C.white, transform: SKEW}}>{team.name}</div>
						<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 44, color: win ? C.green : C.white, transform: SKEW, textShadow: win ? `0 0 24px ${C.green}` : 'none', fontVariantNumeric: 'tabular-nums'}}>
							{label}
						</div>
					</div>
					<div style={{marginTop: 8, height: 24, borderRadius: 12, background: '#ffffff14', position: 'relative', overflow: 'hidden', transform: SKEW}}>
						<div
							style={{
								position: 'absolute',
								left: 0,
								top: 0,
								bottom: 0,
								width: `${fill}%`,
								borderRadius: 12,
								background: win ? C.green : `linear-gradient(90deg, #5a1fd1, ${C.purple}, #a77bff)`,
								boxShadow: win ? `0 0 24px ${C.green}` : `0 0 18px ${C.purple}`,
								overflow: 'hidden',
							}}
						>
							<div style={{position: 'absolute', top: 0, bottom: 0, left: `${shine}%`, width: '18%', background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.45), transparent)'}} />
						</div>
					</div>
				</div>
			</div>
		</div>
	);
};

// "+1" que sale de la fila ganadora y vuela a su casilla del marcador
const Plus1: React.FC<{at: number; fromY: number; team: TeamId}> = ({at, fromY, team}) => {
	const f = useCurrentFrame();
	const t = f - at;
	if (t < 0 || t > 14) return null;
	const p = ci(t, [3, 11], [0, 1], Easing.in(Easing.cubic));
	const x = CX + 300 + (COL[team] - (CX + 300)) * p;
	const y = fromY + (PIPS_Y - fromY) * p;
	return (
		<div
			style={{
				position: 'absolute',
				left: x - 80,
				top: y - 50,
				width: 160,
				textAlign: 'center',
				fontFamily: HEAD,
				fontWeight: 900,
				fontSize: 84,
				color: C.green,
				textShadow: `0 0 30px ${C.green}`,
				scale: `${ci(t, [0, 3, 11], [2, 1.1, 0.3], BACK)}`,
				opacity: ci(t, [10, 14], [1, 0]),
			}}
		>
			+1
		</div>
	);
};

const Source: React.FC<{text: string; op?: number}> = ({text, op = 1}) => <div style={{...centered(1222), fontFamily: BODY, fontWeight: 600, fontSize: 22, color: '#8a8499', opacity: op}}>{text}</div>;

const Round12: React.FC<{r: 0 | 1}> = ({r}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const start = r === 0 ? T.r1 : T.r2;
	const end = r === 0 ? T.r2 : T.tension;
	const point = r === 0 ? T.r1Point : T.r2Point;
	if (f < start || f >= end) return null;
	const round = ROUNDS[r];
	const ids = TEAMS.map((t) => t.id);
	const sorted = [...ids].sort((a, b) => round.scores[b] - round.scores[a]);
	const reorderAt = start + 64;
	const winnerY = ROW_Y[r === 1 ? 0 : ids.indexOf(round.winner)];
	return (
		<AbsoluteFill style={sceneStyle(f, start, end)}>
			<RoundTitle r={r} start={start} />
			{ids.map((id, i) => {
				const enter = ci(f, [start + 14 + i * 4, start + 24 + i * 4], [0, 1], EASE);
				const grow = ci(f, [start + 22 + i * 4, start + 60 + i * 4], [0, 1], Easing.out(Easing.cubic));
				const v = round.scores[id] * grow;
				const sw = r === 1 ? spring({frame: f - reorderAt, fps, config: {damping: 14}}) : 0;
				const y = ROW_Y[i] + (ROW_Y[sorted.indexOf(id)] - ROW_Y[i]) * sw;
				return <Row key={id} id={id} y={y} fill={v} label={fmt(v)} win={f >= point && id === round.winner} enter={enter} />;
			})}
			<Plus1 at={point} fromY={winnerY + 20} team={round.winner} />
			<Burst at={point} x={CX + 320} y={winnerY + 30} />
			<Source text={SOURCE} op={ci(f, [start + 30, start + 40], [0, 1])} />
		</AbsoluteFill>
	);
};

// ---------- Tensión ----------
const Tension: React.FC = () => {
	const f = useCurrentFrame();
	if (f < T.tension || f >= T.r3) return null;
	const typed = 'SI GANA CLAUDE…';
	const n = Math.floor(ci(f, [T.tension + 24, T.tension + 44], [0, typed.length]));
	const out = ci(f, [T.r3 - 10, T.r3], [1, 0]);
	const score: [string, number][] = [
		['CHATGPT', 1],
		['GEMINI', 1],
		['CLAUDE', 0],
	];
	return (
		<AbsoluteFill style={{opacity: out}}>
			<div style={{...centered(300), opacity: ci(f, [T.tension + 6, T.tension + 16], [0, 1])}}>
				<div style={{fontFamily: BODY, fontWeight: 800, fontSize: 22, color: MUTED, letterSpacing: 6}}>MARCADOR</div>
				<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 34, color: C.white, marginTop: 10, transform: SKEW, whiteSpace: 'nowrap'}}>
					{score.map(([name, v], i) => (
						<span key={name}>
							{name} <span style={{color: v ? C.green : '#6c6680'}}>{v}</span>
							{i < 2 && <span style={{color: C.purple}}>{'  ·  '}</span>}
						</span>
					))}
				</div>
			</div>
			<div style={{...centered(1200), fontFamily: HEAD, fontWeight: 900, fontSize: 54, color: C.white, transform: SKEW}}>
				{typed.slice(0, n)}
				<span style={{opacity: f % 14 < 7 ? 1 : 0, color: C.purple}}>|</span>
			</div>
			<div
				style={{
					...centered(1270),
					fontFamily: HEAD,
					fontWeight: 900,
					fontSize: 60,
					color: '#c9a8ff',
					textShadow: `0 0 30px ${C.purple}`,
					scale: `${ci(f, [T.tick, T.tick + 6], [1.8, 1], BACK)}`,
					opacity: ci(f, [T.tick, T.tick + 2], [0, 1]),
					transform: SKEW,
				}}
			>
				1 · 1 · 1
			</div>
		</AbsoluteFill>
	);
};

// ---------- Ronda final ----------
const claudeCount = (f: number) => {
	if (f < T.r3 + 60) return 0;
	if (f < T.claudeHoldStart) return Math.round(ci(f, [T.r3 + 60, T.claudeHoldStart], [0, 746], Easing.out(Easing.quad)));
	if (f < T.claudeHoldEnd) return 746;
	return Math.round(ci(f, [T.claudeHoldEnd, T.claudeHoldEnd + 1, T.claudeHoldEnd + 33], [746, 747, 802]));
};

const Round3: React.FC = () => {
	const f = useCurrentFrame();
	if (f < T.r3 || f >= T.tie) return null;
	const round = ROUNDS[2];
	const gem = Math.round(ci(f, [T.r3 + 22, T.r3 + 46], [0, 713], Easing.out(Easing.quad)));
	const gpt = Math.round(ci(f, [T.r3 + 40, T.r3 + 64], [0, 746], Easing.out(Easing.quad)));
	const cla = claudeCount(f);
	const revealed = f >= T.reveal;
	const hold = f >= T.claudeHoldStart && f < T.claudeHoldEnd;
	const focus = ci(f, [T.r3 + 60, T.claudeHoldStart], [0, 1], EASE) * ci(f, [T.reveal, T.reveal + 8], [1, 0]);
	const off = ci(f, [T.powerOff, T.powerOff + 10], [0, 1], Easing.in(Easing.cubic));
	const rows: {id: TeamId; n: number; at: number}[] = [
		{id: 'gemini', n: gem, at: T.r3 + 18},
		{id: 'chatgpt', n: gpt, at: T.r3 + 36},
		{id: 'claude', n: cla, at: T.r3 + 54},
	];
	const base = sceneStyle(f, T.r3, T.tie + 40);
	return (
		<AbsoluteFill style={{...base, transform: off > 0 ? `scale(${1 + off * 0.15}, ${Math.max(0.004, 1 - off)})` : undefined, filter: off > 0 ? `brightness(${1 + off * 2.5})` : base.filter}}>
			<RoundTitle r={2} start={T.r3} />
			{rows.map((r, i) => {
				const isC = r.id === 'claude';
				return (
					<Row
						key={r.id}
						id={r.id}
						y={ROW_Y[i]}
						fill={revealed ? round.scores[r.id] : r.n / 10}
						label={revealed ? fmt(round.scores[r.id]) : `${r.n}`}
						win={isC && f >= T.r3Point}
						focus={isC ? focus + (hold ? Math.pow(Math.abs(Math.sin((f - T.claudeHoldStart) / 9)), 6) * 0.5 : 0) : 0}
						dim={isC ? 0 : focus}
						enter={ci(f, [r.at, r.at + 10], [0, 1], EASE)}
					/>
				);
			})}
			{hold ? (
				<div style={{...centered(1212), fontFamily: HEAD, fontWeight: 900, fontSize: 38, color: '#c9a8ff', transform: SKEW, opacity: 0.55 + 0.45 * Math.abs(Math.sin((f - T.claudeHoldStart) / 9))}}>
					¿SUPERA LOS 746?
				</div>
			) : (
				<Source text={revealed ? SOURCE : 'Aciertos sobre 1 000 · sin herramientas'} op={ci(f, [T.r3 + 30, T.r3 + 40], [0, 1])} />
			)}
			<Plus1 at={T.r3Point} fromY={ROW_Y[2] + 20} team="claude" />
			<Burst at={T.r3Point} x={CX + 320} y={ROW_Y[2] + 30} />
		</AbsoluteFill>
	);
};

// ---------- Empate ----------
const Tie: React.FC = () => {
	const f = useCurrentFrame();
	if (f < T.tie || f >= T.outro) return null;
	const sub = f - T.tieHits[2] - 4;
	return (
		<AbsoluteFill style={{backgroundColor: '#050507', opacity: ci(f, [T.outro - 6, T.outro], [1, 0])}}>
			<AbsoluteFill style={{background: `radial-gradient(800px 600px at 540px 860px, ${C.purple}44, transparent 70%)`}} />
			<div style={{position: 'absolute', top: 730, left: 0, width: 1080, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 28}}>
				{T.tieHits.map((h, i) => {
					const t = f - h;
					return (
						<React.Fragment key={i}>
							<GlitchText
								amount={ci(t, [0, 5], [14, 0])}
								style={{fontFamily: HEAD, fontWeight: 900, fontSize: 250, lineHeight: 1, color: C.white, scale: `${ci(t, [0, 5], [2.6, 1], BACK)}`, opacity: t >= 0 ? 1 : 0, transform: SKEW, textShadow: `0 0 40px ${C.purple}`}}
							>
								1
							</GlitchText>
							{i < 2 && <div style={{width: 54, height: 18, borderRadius: 9, background: C.purple, scale: `${ci(t, [2, 8], [0, 1], BACK)} 1`, boxShadow: `0 0 24px ${C.purple}`, transform: SKEW}} />}
						</React.Fragment>
					);
				})}
			</div>
			<div style={{...centered(1070)}}>
				<GlitchText
					amount={sub >= 0 ? ci(sub, [0, 5], [10, 0]) : 0}
					style={{fontFamily: HEAD, fontWeight: 900, fontSize: 62, color: C.white, opacity: ci(sub, [0, 3], [0, 1]), scale: `${ci(sub, [0, 6], [1.4, 1], BACK)}`, transform: SKEW, letterSpacing: 2}}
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
	if (f < T.outro || f >= T.end) return null;
	const l = f - T.outro;
	const out = ci(f, [T.loopBack, T.loopBack + 8], [1, 0]);
	const logoIn = spring({frame: l - 26, fps, config: {damping: 11, stiffness: 100}});
	return (
		<AbsoluteFill style={{opacity: out}}>
			<div style={{...centered(276), scale: `${ci(l, [0, 8], [0.5, 1], BACK)}`, opacity: ci(l, [0, 4], [0, 1])}}>
				<span style={{display: 'inline-block', padding: '10px 30px', borderRadius: 12, background: C.green, color: C.black, fontFamily: HEAD, fontWeight: 900, fontSize: 34, letterSpacing: 6, transform: SKEW, boxShadow: `0 0 30px ${C.green}88`}}>
					REVANCHA
				</span>
			</div>
			<div style={{...centered(900), fontFamily: HEAD, fontWeight: 900, fontSize: 78, lineHeight: 1.05, color: C.green, transform: SKEW, textShadow: `0 0 36px ${C.green}66`}}>
				{['TU EQUIPO +', '¿QUIÉN?'].map((w, i) => (
					<div key={i} style={{opacity: ci(l, [14 + i * 6, 18 + i * 6], [0, 1]), translate: `0px ${ci(l, [14 + i * 6, 22 + i * 6], [40, 0], EASE)}px`}}>
						{w}
					</div>
				))}
			</div>
			<div style={{position: 'absolute', left: CX - 100, top: 1092, width: 200, height: 200}}>
				<div style={{position: 'absolute', inset: -50, borderRadius: '50%', background: `radial-gradient(circle, ${C.purple}99, transparent 65%)`, scale: `${(0.85 + Math.sin(l / 6) * 0.08) * logoIn}`}} />
				<Img src={staticFile('vg-logo.jpg')} style={{width: 200, height: 200, mixBlendMode: 'screen', scale: `${logoIn}`, rotate: `${(1 - logoIn) * -180}deg`}} />
			</div>
			<div style={{...centered(1300), fontFamily: BODY, fontWeight: 800, fontSize: 24, letterSpacing: 2, color: MUTED, opacity: ci(l, [36, 46], [0, 1])}}>
				Menos esfuerzo. Más GOD.
			</div>
		</AbsoluteFill>
	);
};

// ---------- Subtítulos: palabra activa resaltada ----------
const Subtitles: React.FC = () => {
	const f = useCurrentFrame();
	const s = SUBS.find((x) => f >= x.from - 2 && f < x.to);
	if (!s) return null;
	const op = ci(f, [s.from - 2, s.from + 1], [0, 1]) * ci(f, [s.to - 3, s.to], [1, 0]);
	const cur = s.words.reduce((acc, w, i) => (f >= w.f ? i : acc), -1);
	return (
		<div style={{...centered(1372, 880), opacity: op, lineHeight: 1.35}}>
			{s.words.map((w, i) => {
				const active = i === cur;
				const said = i <= cur;
				return (
					<span
						key={i}
						style={{
							display: 'inline-block',
							margin: '0 1px',
							padding: '0 7px',
							borderRadius: 10,
							background: active ? C.purple : 'transparent',
							fontFamily: BODY,
							fontWeight: 800,
							fontSize: 44,
							color: C.white,
							opacity: said ? 1 : 0.45,
							WebkitTextStroke: active ? '0px' : '7px #000',
							paintOrder: 'stroke fill',
							scale: `${active ? ci(f, [w.f, w.f + 4], [1.18, 1.06], BACK) : 1}`,
							boxShadow: active ? `0 0 20px ${C.purple}aa` : 'none',
						}}
					>
						{w.w}
					</span>
				);
			})}
		</div>
	);
};

// ---------- Audio ----------
const Sfx: React.FC<{at: number; src: string; vol?: number; dur?: number}> = ({at, src, vol = 1, dur}) => (
	<Sequence from={Math.round(at)} durationInFrames={dur} layout="none">
		<Audio src={staticFile(`audio/${src}`)} volume={vol} />
	</Sequence>
);

const Sound: React.FC = () => (
	<>
		<Audio src={staticFile('audio/music.wav')} volume={0.32} />
		{VO.map((v, i) => (
			<Sfx key={i} at={v.at * 30} src={v.src} vol={1} />
		))}
		<Sfx at={0} src="tick.wav" vol={0.45} />
		<Sfx at={30} src="tick.wav" vol={0.45} />
		<Sfx at={60} src="tick.wav" vol={0.45} />
		<Sfx at={T.gatesClose} src="slam.wav" vol={0.7} />
		<Sfx at={T.r1 - 6} src="whoosh.wav" vol={0.45} />
		<Sfx at={T.r1Point} src="chime.wav" vol={0.5} />
		<Sfx at={T.r2 - 6} src="whoosh.wav" vol={0.45} />
		<Sfx at={T.r2Point} src="chime.wav" vol={0.5} />
		<Sfx at={T.tick} src="tick.wav" vol={0.9} />
		<Sfx at={T.r3 - 6} src="whoosh.wav" vol={0.45} />
		<Sfx at={T.r3 + 22} src="counter.wav" vol={0.3} dur={T.claudeHoldStart - (T.r3 + 22)} />
		<Sfx at={T.claudeHoldEnd} src="counter.wav" vol={0.3} dur={33} />
		<Sfx at={T.r3Point} src="chime.wav" vol={0.6} />
		<Sfx at={T.powerOff} src="powerdown.wav" vol={0.6} />
		{T.tieHits.map((h) => (
			<Sfx key={h} at={h} src="hit.wav" vol={0.6} />
		))}
		<Sfx at={T.outro - 6} src="whoosh.wav" vol={0.45} />
		<Sfx at={T.outro + 26} src="chime.wav" vol={0.4} />
	</>
);

export const Doomsday: React.FC = () => {
	const f = useCurrentFrame();
	const dark = f >= T.tension && f < T.r3 ? ci(f, [T.tension, T.tension + 20], [0, 0.4]) * ci(f, [T.r3 - 10, T.r3], [1, 0]) : 0;
	return (
		<AbsoluteFill style={{backgroundColor: C.black, overflow: 'hidden'}}>
			<Camera>
				<Background dark={dark} />
				<TopTag />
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
			<WinGlow />
			<Whip at={T.r1} />
			<Whip at={T.r2} />
			<Whip at={T.r3} />
			<Whip at={T.outro} />
			<Subtitles />
			<Sound />
		</AbsoluteFill>
	);
};
