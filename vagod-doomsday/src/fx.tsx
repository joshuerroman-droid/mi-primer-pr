import React from 'react';
import {AbsoluteFill, interpolate, random, useCurrentFrame, Easing} from 'remotion';
import {C, T} from './data';

export const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const ci = (f: number, i: number[], o: number[], easing?: (n: number) => number) =>
	interpolate(f, i, o, {...cl, easing});
export const EASE = Easing.bezier(0.16, 1, 0.3, 1);
export const BACK = Easing.bezier(0.34, 1.56, 0.64, 1);

// Impactos: [cuadro, fuerza]
export const IMPACTS: [number, number][] = [
	[T.gatesClose, 1.2],
	[T.r1Point, 0.8],
	[T.r2Point, 0.8],
	[T.tick, 0.6],
	[T.r3Point, 1],
	[T.tieHits[0], 1.1],
	[T.tieHits[1], 1.1],
	[T.tieHits[2], 1.4],
];

const decay = (f: number, at: number, len: number) => (f >= at && f < at + len ? 1 - (f - at) / len : 0);

export const impactAt = (f: number) => {
	let shakeX = 0;
	let shakeY = 0;
	let punch = 0;
	for (const [at, k] of IMPACTS) {
		const d = decay(f, at, 10);
		if (d > 0) {
			shakeX += Math.sin(f * 12.9 + at) * 12 * k * d * d;
			shakeY += Math.cos(f * 15.3 + at) * 10 * k * d * d;
			punch += 0.035 * k * d * d;
		}
	}
	return {shakeX, shakeY, punch};
};

// Cámara: solo golpes en los impactos y un empuje lento en la tensión. Todo queda centrado.
export const Camera: React.FC<{children: React.ReactNode}> = ({children}) => {
	const f = useCurrentFrame();
	const {shakeX, shakeY, punch} = impactAt(f);
	const push = f >= T.tension && f < T.r3 ? ci(f, [T.tension, T.r3], [0, 0.06], Easing.inOut(Easing.quad)) : 0;
	return <AbsoluteFill style={{translate: `${shakeX}px ${shakeY}px`, scale: `${1 + punch + push}`}}>{children}</AbsoluteFill>;
};

// Brillo de victoria: halo verde suave desde el centro, sin lavar la pantalla
export const WinGlow: React.FC = () => {
	const f = useCurrentFrame();
	const k = Math.max(...[T.r1Point, T.r2Point, T.r3Point].map((p) => decay(f, p, 18)));
	if (k <= 0) return null;
	return <AbsoluteFill style={{background: `radial-gradient(900px 900px at 540px 900px, ${C.green}55, transparent 70%)`, opacity: k, pointerEvents: 'none'}} />;
};

// Fondo "Neon Rebel": negro carbón, luz morada de escenario desde abajo, haces diagonales y polvo de luz
export const Background: React.FC<{dark?: number}> = ({dark = 0}) => {
	const f = useCurrentFrame();
	const pulse = 0.85 + Math.sin(f / 22) * 0.15;
	return (
		<AbsoluteFill style={{backgroundColor: C.black, overflow: 'hidden'}}>
			<AbsoluteFill
				style={{
					background: `radial-gradient(1100px 700px at 540px 1950px, ${C.purple}cc, transparent 70%),
					radial-gradient(700px 500px at 540px 160px, ${C.purple}40, transparent 70%)`,
					opacity: pulse,
				}}
			/>
			{[0, 1, 2].map((i) => (
				<div
					key={i}
					style={{
						position: 'absolute',
						top: -400,
						height: 2800,
						left: 540 + (i - 1) * 380 - 65 + Math.sin(f / 40 + i * 2) * 60,
						width: 130,
						background: `linear-gradient(180deg, transparent, ${C.purple}33 45%, transparent)`,
						rotate: `${(i - 1) * 14 + 6}deg`,
						filter: 'blur(18px)',
					}}
				/>
			))}
			<div style={{position: 'absolute', left: 0, right: 0, top: 1560, height: 3, background: `linear-gradient(90deg, transparent, ${C.purple}, transparent)`, opacity: 0.7, boxShadow: `0 0 30px 6px ${C.purple}88`}} />
			<Particles />
			<AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, transparent 50%, rgba(0,0,0,0.75) 100%)'}} />
			<AbsoluteFill style={{background: '#000', opacity: dark}} />
		</AbsoluteFill>
	);
};

export const Particles: React.FC<{count?: number}> = ({count = 34}) => {
	const f = useCurrentFrame();
	return (
		<AbsoluteFill>
			{new Array(count).fill(0).map((_, i) => {
				const x = random(`x${i}`) * 1080;
				const sp = 0.4 + random(`s${i}`) * 1.4;
				const y = 1920 - ((random(`y${i}`) * 1920 + f * sp * 2.5) % 2000);
				const s = 2 + random(`r${i}`) * 4;
				const tw = 0.25 + 0.6 * Math.abs(Math.sin(f / (8 + random(`t${i}`) * 10) + i));
				return (
					<div
						key={i}
						style={{
							position: 'absolute',
							left: x + Math.sin(f / 25 + i) * 14,
							top: y,
							width: s,
							height: s,
							borderRadius: '50%',
							background: i % 4 === 0 ? C.white : '#b48cff',
							opacity: tw * 0.6,
							boxShadow: `0 0 ${s * 3}px ${C.purple}`,
						}}
					/>
				);
			})}
		</AbsoluteFill>
	);
};

// Ráfaga desde un punto (victorias)
export const Burst: React.FC<{at: number; x: number; y: number; color?: string}> = ({at, x, y, color = C.green}) => {
	const f = useCurrentFrame();
	const t = f - at;
	if (t < 0 || t > 30) return null;
	return (
		<>
			{new Array(28).fill(0).map((_, i) => {
				const ang = (i / 28) * Math.PI * 2 + random(`b${at}${i}`) * 0.3;
				const v = 14 + random(`v${at}${i}`) * 20;
				const d = v * t * (1 - t / 60);
				const s = 5 + random(`z${at}${i}`) * 7;
				return (
					<div
						key={i}
						style={{
							position: 'absolute',
							left: x + Math.cos(ang) * d,
							top: y + Math.sin(ang) * d,
							width: s,
							height: s * (i % 2 ? 1 : 3),
							background: i % 3 === 0 ? C.white : color,
							borderRadius: 3,
							rotate: `${ang * 57 + 90}deg`,
							opacity: 1 - t / 30,
						}}
					/>
				);
			})}
		</>
	);
};

// Transición de marca: franja morada ancha y línea verde inclinadas que cruzan la pantalla
export const Whip: React.FC<{at: number}> = ({at}) => {
	const f = useCurrentFrame();
	const t = f - at + 7;
	if (t < 0 || t > 16) return null;
	return (
		<AbsoluteFill style={{pointerEvents: 'none', overflow: 'hidden'}}>
			{[0, 1].map((i) => {
				const x = interpolate(t - i * 2, [0, 13], [1300, -1700], {...cl, easing: Easing.inOut(Easing.cubic)});
				return (
					<div
						key={i}
						style={{
							position: 'absolute',
							top: -300,
							bottom: -300,
							left: x,
							width: i === 0 ? 900 : 120,
							background: i === 0 ? C.purple : C.green,
							transform: 'skewX(-14deg)',
						}}
					/>
				);
			})}
		</AbsoluteFill>
	);
};

// Entrada/salida de escena: deslizamiento corto con desenfoque de movimiento
export const sceneStyle = (f: number, start: number, end: number): React.CSSProperties => {
	const inP = ci(f, [start, start + 10], [0, 1], EASE);
	const outP = ci(f, [end - 7, end], [0, 1], Easing.in(Easing.cubic));
	return {
		translate: `${(1 - inP) * 220 - outP * 220}px 0px`,
		opacity: Math.min(inP, 1 - outP),
		filter: inP < 1 || outP > 0 ? `blur(${(1 - inP) * 8 + outP * 8}px)` : undefined,
	};
};

// Texto con separación RGB (glitch) solo en los golpes
export const GlitchText: React.FC<{children: React.ReactNode; amount: number; style?: React.CSSProperties}> = ({children, amount, style}) => (
	<div style={{position: 'relative', ...style}}>
		{amount > 0.5 && (
			<>
				<div style={{position: 'absolute', inset: 0, color: C.purple, translate: `${-amount}px 0px`, opacity: 0.9}}>{children}</div>
				<div style={{position: 'absolute', inset: 0, color: '#3ff0ff', translate: `${amount}px 0px`, opacity: 0.6}}>{children}</div>
			</>
		)}
		<div style={{position: 'relative'}}>{children}</div>
	</div>
);
