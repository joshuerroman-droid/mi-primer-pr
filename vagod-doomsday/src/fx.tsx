import React from 'react';
import {AbsoluteFill, interpolate, random, useCurrentFrame, Easing} from 'remotion';
import {C, T} from './data';

export const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const ci = (f: number, i: number[], o: number[], easing?: (n: number) => number) =>
	interpolate(f, i, o, {...cl, easing});
export const EASE = Easing.bezier(0.16, 1, 0.3, 1);
export const BACK = Easing.bezier(0.34, 1.56, 0.64, 1);

// Impactos: [cuadro, fuerza]. Mueven la cámara, la sacuden y la hacen "golpear".
export const IMPACTS: [number, number][] = [
	[0, 0.6],
	[30, 0.6],
	[60, 0.6],
	[T.gatesClose, 1.4],
	[T.r1, 0.5],
	[T.r1Point, 1],
	[T.r2, 0.5],
	[T.r2Point, 1],
	[T.tick, 0.9],
	[T.r3, 1.1],
	[T.claudeHoldEnd + 5, 1.2],
	[T.r3Point, 1],
	[T.tieHits[0], 1.3],
	[T.tieHits[1], 1.3],
	[T.tieHits[2], 1.6],
	[T.outro, 0.8],
];

const decay = (f: number, at: number, len: number) => (f >= at && f < at + len ? 1 - (f - at) / len : 0);

export const impactAt = (f: number) => {
	let shakeX = 0;
	let shakeY = 0;
	let punch = 0;
	let flash = 0;
	for (const [at, k] of IMPACTS) {
		const d = decay(f, at, 12);
		if (d > 0) {
			shakeX += Math.sin(f * 12.9 + at) * 22 * k * d * d;
			shakeY += Math.cos(f * 15.3 + at) * 18 * k * d * d;
			punch += 0.07 * k * d * d;
		}
		flash = Math.max(flash, decay(f, at, 6) * Math.min(1, k * 0.5));
	}
	return {shakeX, shakeY, punch, flash};
};

// Cámara global: deriva lenta + golpes en cada impacto
export const Camera: React.FC<{children: React.ReactNode}> = ({children}) => {
	const f = useCurrentFrame();
	const {shakeX, shakeY, punch} = impactAt(f);
	const driftX = Math.sin(f / 50) * 10;
	const driftY = Math.cos(f / 60) * 8;
	const roll = Math.sin(f / 70) * 0.8 + shakeX * 0.04;
	// empuje lento durante la tensión
	const tensionPush = ci(f, [T.tension, T.r3 - 1], [0, 0.12], Easing.inOut(Easing.quad)) * (f < T.r3 ? 1 : 0);
	return (
		<AbsoluteFill
			style={{
				translate: `${driftX + shakeX}px ${driftY + shakeY}px`,
				scale: `${1 + punch + tensionPush}`,
				rotate: `${roll}deg`,
			}}
		>
			{children}
		</AbsoluteFill>
	);
};

export const Flash: React.FC = () => {
	const f = useCurrentFrame();
	const {flash} = impactAt(f);
	const green = [T.r1Point, T.r2Point, T.r3Point].some((p) => f >= p && f < p + 6);
	return <AbsoluteFill style={{background: green ? C.green : C.white, opacity: flash * 0.55, mixBlendMode: 'screen', pointerEvents: 'none'}} />;
};

// Fondo: piso de rejilla en perspectiva que avanza + nebulosa + partículas
export const Background: React.FC<{dark?: number}> = ({dark = 0}) => {
	const f = useCurrentFrame();
	const speed = f < T.tension ? 9 : f < T.r3 ? 2 : 14;
	const pos = f * speed;
	return (
		<AbsoluteFill style={{backgroundColor: C.black, overflow: 'hidden'}}>
			<AbsoluteFill
				style={{
					background: `radial-gradient(1000px 800px at ${540 + Math.sin(f / 30) * 200}px ${500 + Math.cos(f / 40) * 120}px, ${C.purple}66, transparent 70%),
					radial-gradient(900px 700px at ${540 - Math.sin(f / 35) * 250}px 1600px, ${C.purple}55, transparent 70%)`,
				}}
			/>
			<div style={{position: 'absolute', left: -1000, right: -1000, top: 1050, height: 1400, perspective: 600, overflow: 'hidden'}}>
				<div
					style={{
						position: 'absolute',
						inset: 0,
						transform: 'rotateX(72deg)',
						transformOrigin: 'top center',
						backgroundImage: `linear-gradient(${C.purple}cc 2px, transparent 2px), linear-gradient(90deg, ${C.purple}cc 2px, transparent 2px)`,
						backgroundSize: '120px 120px',
						backgroundPosition: `0px ${pos}px`,
						maskImage: 'linear-gradient(to bottom, transparent 0%, black 30%, black 100%)',
						opacity: 0.55,
					}}
				/>
			</div>
			{/* horizonte */}
			<div style={{position: 'absolute', left: 0, right: 0, top: 1040, height: 4, background: C.purple, boxShadow: `0 0 40px 10px ${C.purple}`, opacity: 0.8}} />
			<Particles />
			<AbsoluteFill style={{background: '#000', opacity: dark}} />
		</AbsoluteFill>
	);
};

export const Particles: React.FC<{count?: number}> = ({count = 46}) => {
	const f = useCurrentFrame();
	return (
		<AbsoluteFill>
			{new Array(count).fill(0).map((_, i) => {
				const x = random(`x${i}`) * 1080;
				const sp = 0.6 + random(`s${i}`) * 2.2;
				const y = 1920 - ((random(`y${i}`) * 1920 + f * sp * 3) % 2000);
				const s = 2 + random(`r${i}`) * 5;
				const tw = 0.3 + 0.7 * Math.abs(Math.sin(f / (6 + random(`t${i}`) * 10) + i));
				return (
					<div
						key={i}
						style={{
							position: 'absolute',
							left: x + Math.sin(f / 20 + i) * 20,
							top: y,
							width: s,
							height: s,
							borderRadius: '50%',
							background: i % 3 === 0 ? C.green : i % 3 === 1 ? C.purple : C.white,
							opacity: tw * 0.8,
							boxShadow: `0 0 ${s * 3}px ${i % 3 === 0 ? C.green : C.purple}`,
						}}
					/>
				);
			})}
		</AbsoluteFill>
	);
};

// Ráfaga de partículas desde un punto (victorias)
export const Burst: React.FC<{at: number; x: number; y: number; color?: string}> = ({at, x, y, color = C.green}) => {
	const f = useCurrentFrame();
	const t = f - at;
	if (t < 0 || t > 40) return null;
	return (
		<>
			{new Array(36).fill(0).map((_, i) => {
				const ang = (i / 36) * Math.PI * 2 + random(`b${at}${i}`) * 0.3;
				const v = 18 + random(`v${at}${i}`) * 26;
				const d = v * t * (1 - t / 80);
				const s = 6 + random(`z${at}${i}`) * 10;
				return (
					<div
						key={i}
						style={{
							position: 'absolute',
							left: x + Math.cos(ang) * d,
							top: y + Math.sin(ang) * d + t * t * 0.15,
							width: s,
							height: s * (i % 2 ? 1 : 2.5),
							background: i % 4 === 0 ? C.white : color,
							borderRadius: 3,
							rotate: `${ang * 57 + t * 12}deg`,
							opacity: 1 - t / 40,
						}}
					/>
				);
			})}
		</>
	);
};

// Barrido de transición: franjas que cruzan la pantalla
export const Whip: React.FC<{at: number}> = ({at}) => {
	const f = useCurrentFrame();
	const t = f - at + 8;
	if (t < 0 || t > 18) return null;
	return (
		<AbsoluteFill style={{pointerEvents: 'none', overflow: 'hidden'}}>
			{[0, 1, 2, 3, 4].map((i) => {
				const x = interpolate(t - i * 1.2, [0, 14], [1400, -1600], cl);
				return (
					<div
						key={i}
						style={{
							position: 'absolute',
							top: -200,
							bottom: -200,
							left: x,
							width: 260 - i * 30,
							background: i % 2 ? C.green : C.purple,
							rotate: '14deg',
							opacity: 0.95,
						}}
					/>
				);
			})}
		</AbsoluteFill>
	);
};

// Entrada/salida de escena con barrido lateral, inclinación y desenfoque
export const sceneStyle = (f: number, start: number, end: number, from: 'right' | 'zoom' = 'right'): React.CSSProperties => {
	const inP = ci(f, [start, start + 10], [0, 1], EASE);
	const outP = ci(f, [end - 8, end], [0, 1], Easing.in(Easing.cubic));
	if (from === 'zoom') {
		return {
			scale: `${interpolate(inP, [0, 1], [1.6, 1]) * interpolate(outP, [0, 1], [1, 0.7])}`,
			opacity: Math.min(inP * 1.5, 1 - outP),
			filter: `blur(${(1 - inP) * 14 + outP * 10}px)`,
		};
	}
	return {
		translate: `${(1 - inP) * 900 - outP * 900}px 0px`,
		transform: `skewX(${(1 - inP) * -18 + outP * 18}deg)`,
		filter: `blur(${(1 - inP) * 10 + outP * 10}px)`,
		opacity: 1 - outP * 0.6,
	};
};

// Texto con separación RGB (glitch)
export const GlitchText: React.FC<{children: React.ReactNode; amount: number; style?: React.CSSProperties}> = ({children, amount, style}) => (
	<div style={{position: 'relative', ...style}}>
		<div style={{position: 'absolute', inset: 0, color: C.purple, translate: `${-amount}px 0px`, opacity: amount > 0.5 ? 0.9 : 0, mixBlendMode: 'screen'}}>{children}</div>
		<div style={{position: 'absolute', inset: 0, color: C.green, translate: `${amount}px 0px`, opacity: amount > 0.5 ? 0.9 : 0, mixBlendMode: 'screen'}}>{children}</div>
		<div style={{position: 'relative'}}>{children}</div>
	</div>
);

// Líneas de escaneo y viñeta
export const Overlay: React.FC = () => {
	const f = useCurrentFrame();
	const tension = f >= T.tension && f < T.r3;
	const beat = tension ? Math.pow(Math.abs(Math.sin(((f - T.tension) / 30) * Math.PI)), 6) : 0;
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			<AbsoluteFill
				style={{
					backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.18) 0px, rgba(0,0,0,0.18) 2px, transparent 2px, transparent 5px)',
					backgroundPosition: `0px ${f * 2}px`,
					opacity: 0.5,
				}}
			/>
			<AbsoluteFill style={{background: `radial-gradient(ellipse at center, transparent ${tension ? 35 - beat * 8 : 55}%, rgba(0,0,0,${tension ? 0.85 : 0.6}) 100%)`}} />
		</AbsoluteFill>
	);
};
