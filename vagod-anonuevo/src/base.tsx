import React, {useLayoutEffect, useRef} from 'react';
import {AbsoluteFill, Easing, interpolate, random, spring, useCurrentFrame} from 'remotion';
import {HEAD} from './fonts';

export const C = {black: '#0B0B0F', purple: '#7B2CFF', green: '#A6FF00', white: '#F5F7FA', lilac: '#B48CFF', deep: '#2A0C63'};
export const CX = 540;
export const CY = 850;
export const ci = (f: number, i: number[], o: number[], easing?: (n: number) => number) =>
	interpolate(f, i, o, {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing});
export const OUT = Easing.bezier(0.16, 1, 0.3, 1);
export const BACK = Easing.bezier(0.34, 1.7, 0.5, 1);
export const IN = Easing.in(Easing.cubic);
export const sp = (f: number, damping = 11, stiffness = 170, mass = 0.7) => (f < 0 ? 0 : spring({frame: f, fps: 30, config: {damping, stiffness, mass}}));
export const beat = (f: number) => Math.exp(-(f % 15) / 4.5);

// Límites de escena (30 fps)
export const S = {hook: 0, list: 60, same: 135, grapes: 194, calzon: 224, maleta: 267, enero: 330, pide: 435, menos: 510, tools: 553, viene: 705, cuenta: 750, feliz: 900, logo: 990, end: 1140};

export const Center: React.FC<{y: number; w?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({y, w = 1000, children, style}) => (
	<div style={{position: 'absolute', left: CX - w / 2, width: w, top: y, textAlign: 'center', ...style}}>{children}</div>
);

// Letra con volumen: capas apiladas hacia abajo + brillo
export const Big: React.FC<{size: number; color?: string; side?: string; depth?: number; glow?: string; children: React.ReactNode; style?: React.CSSProperties}> = ({size, color = C.white, side = C.purple, depth, glow, children, style}) => {
	const d = depth ?? Math.round(size / 11);
	const sh = new Array(d).fill(0).map((_, i) => `${((i + 1) * 0.35).toFixed(1)}px ${i + 1}px 0 ${i > d * 0.7 ? C.deep : side}`);
	sh.push(`0 ${d + 10}px ${size / 4}px ${glow ?? 'rgba(0,0,0,.6)'}`);
	return <span style={{display: 'inline-block', fontFamily: HEAD, fontWeight: 900, fontSize: size, lineHeight: 1, color, letterSpacing: -size * 0.03, textShadow: sh.join(','), whiteSpace: 'pre', ...style}}>{children}</span>;
};

// Escena con entrada y salida "a través de la cámara" y deriva continua
export type Way = 'zoom' | 'back' | 'left' | 'up' | 'cut';
export const Scene: React.FC<{from: number; to: number; enter?: Way; exit?: Way; tilt?: number; children: React.ReactNode}> = ({from, to, enter = 'zoom', exit = 'zoom', tilt = 1, children}) => {
	const f = useCurrentFrame();
	const pre = enter === 'cut' ? 0 : 3;
	const post = exit === 'cut' ? 0 : 4;
	if (f < from - pre || f >= to + post) return null;
	const a = enter === 'cut' ? 1 : ci(f, [from - pre, from + 9], [0, 1], OUT);
	const b = exit === 'cut' ? 0 : ci(f, [to - 6, to + post], [0, 1], IN);
	const t = f - from;
	let s = 1 + t * 0.0007;
	let x = 0;
	let y = 0;
	let r = Math.sin(f / 24) * 0.9 * tilt;
	if (enter === 'zoom') s *= 0.35 + 0.65 * a;
	if (enter === 'back') s *= 2.6 - 1.6 * a;
	if (enter === 'left') { x += (1 - a) * 1100; r += (1 - a) * 9; }
	if (enter === 'up') { y += (1 - a) * 1900; r -= (1 - a) * 6; }
	if (exit === 'zoom') s *= 1 + b * 4;
	if (exit === 'back') s *= 1 - b * 0.8;
	if (exit === 'left') { x -= b * 1100; r -= b * 9; }
	if (exit === 'up') { y -= b * 1900; r += b * 6; }
	const blur = (1 - a) * 14 + b * 14;
	return (
		<AbsoluteFill style={{transformOrigin: `${CX}px ${CY}px`, transform: `translate(${x + Math.sin(f / 31) * 7 * tilt}px, ${y + Math.cos(f / 27) * 9 * tilt}px) rotate(${r}deg) scale(${s})`, opacity: Math.min(ci(a, [0, 0.4], [0, 1]), 1 - ci(b, [0.55, 1], [0, 1])), filter: blur > 0.4 ? `blur(${blur}px)` : undefined}}>
			{children}
		</AbsoluteFill>
	);
};

// Sacudida y golpe de cámara en los impactos
const HITS: [number, number][] = [[114, 1.3], [331, 0.9], [510, 1.8], [661, 0.7], [750, 1], [780, 1], [810, 1], [840, 1.1], [870, 1.3], [900, 1.6], [926, 1.5], [995, 0.7], [1002, 0.8], [1017, 0.9], [1074, 0.9]];
export const Camera: React.FC<{children: React.ReactNode}> = ({children}) => {
	const f = useCurrentFrame();
	let x = 0, y = 0, p = 0;
	for (const [at, k] of HITS) {
		const t = f - at;
		if (t < 0 || t > 12) continue;
		const d = (1 - t / 12) ** 2 * k;
		x += Math.sin(t * 2.4 + at) * 20 * d;
		y += Math.cos(t * 2.9 + at) * 18 * d;
		p += 0.06 * d;
	}
	const pulse = f > 135 && f < 435 ? beat(f) * 0.012 : f >= 510 && f < 990 ? beat(f) * 0.018 : 0;
	return <AbsoluteFill style={{transformOrigin: `${CX}px ${CY}px`, transform: `translate(${x}px,${y}px) scale(${1 + p + pulse})`}}>{children}</AbsoluteFill>;
};

export const Rays: React.FC<{color: string; n?: number; speed?: number; op?: number; y?: number}> = ({color, n = 14, speed = 0.5, op = 0.4, y = CY}) => {
	const f = useCurrentFrame();
	const a = 360 / n;
	return (
		<div style={{position: 'absolute', left: CX - 1400, top: y - 1400, width: 2800, height: 2800, borderRadius: '50%', opacity: op, rotate: `${f * speed}deg`, background: `repeating-conic-gradient(${color} 0deg ${a * 0.42}deg, transparent ${a * 0.5}deg ${a * 0.92}deg, ${color} ${a}deg)`, maskImage: 'radial-gradient(circle, rgba(0,0,0,.9) 5%, transparent 62%)'}} />
	);
};

export const Backdrop: React.FC = () => {
	const f = useCurrentFrame();
	const quiet = f >= S.pide && f < S.menos ? ci(f, [435, 455], [1, 0.25]) : 1;
	const e = quiet * (0.75 + 0.25 * beat(f));
	const heavy = f >= S.enero && f < S.pide;
	return (
		<AbsoluteFill style={{background: C.black, overflow: 'hidden'}}>
			<AbsoluteFill style={{opacity: e, background: `radial-gradient(900px 700px at ${540 + Math.sin(f / 37) * 330}px ${1500 + Math.cos(f / 29) * 220}px, ${C.purple}${heavy ? '88' : 'bb'}, transparent 70%), radial-gradient(760px 640px at ${540 + Math.cos(f / 33) * 380}px ${330 + Math.sin(f / 41) * 200}px, ${C.purple}88, transparent 70%)`}} />
			{!heavy && <Rays color={C.purple} op={0.3 * e} />}
			{new Array(46).fill(0).map((_, i) => {
				const z = 0.3 + random(`z${i}`) * 1.3;
				const y = 2000 - ((random(`y${i}`) * 2100 + f * z * 5) % 2100);
				const s = 3 + z * z * 7;
				return <div key={i} style={{position: 'absolute', left: random(`x${i}`) * 1080 + Math.sin(f / 22 + i) * 24 * z, top: y, width: s, height: s, borderRadius: '50%', background: i % 5 === 0 ? C.green : i % 3 ? C.lilac : C.white, opacity: quiet * (0.2 + 0.5 * Math.abs(Math.sin(f / 9 + i))), filter: z > 1.2 ? 'blur(3px)' : undefined}} />;
			})}
		</AbsoluteFill>
	);
};

export const Ring: React.FC<{at: number; color?: string; y?: number; x?: number; max?: number; w?: number}> = ({at, color = C.white, y = CY, x = CX, max = 2200, w = 60}) => {
	const f = useCurrentFrame() - at;
	if (f < 0 || f > 22) return null;
	const s = ci(f, [0, 22], [40, max], OUT);
	return <div style={{position: 'absolute', left: x - s / 2, top: y - s / 2, width: s, height: s, borderRadius: '50%', border: `${ci(f, [0, 22], [w, 0])}px solid ${color}`, opacity: 1 - f / 22}} />;
};

export const Shards: React.FC<{at: number; n?: number; x?: number; y?: number; colors?: string[]; v?: number; life?: number}> = ({at, n = 46, x = CX, y = CY, colors = [C.green, C.white, C.purple], v = 34, life = 34}) => {
	const f = useCurrentFrame() - at;
	if (f < 0 || f > life) return null;
	return (
		<>
			{new Array(n).fill(0).map((_, i) => {
				const a = random(`sa${at}${i}`) * Math.PI * 2;
				const q = v * (0.35 + random(`sv${at}${i}`));
				const d = (q * (1 - Math.exp(-f * 0.09))) / 0.09;
				const s = 10 + random(`ss${at}${i}`) * 26;
				return <div key={i} style={{position: 'absolute', left: x + Math.cos(a) * d, top: y + Math.sin(a) * d + f * f * 0.55, width: s, height: s * (i % 2 ? 0.45 : 1), background: colors[i % colors.length], borderRadius: i % 3 ? 3 : '50%', transform: `rotate(${f * (12 - (i % 25))}deg) rotateX(${f * 19 + i * 40}deg)`, opacity: ci(f, [life * 0.6, life], [1, 0])}} />;
			})}
		</>
	);
};

// Fuegos artificiales en canvas: trayectorias calculadas, con estela y luz aditiva
const SHOWS: [number, number, number, number, string][] = [
	[900, 540, 760, 1.5, C.green], [912, 230, 480, 1, C.purple], [922, 850, 430, 1.1, C.white], [936, 540, 330, 1.2, C.green], [948, 210, 980, 1, C.lilac], [960, 880, 900, 1.1, C.green], [973, 390, 400, 1.1, C.white], [987, 760, 520, 1.2, C.purple],
	[1005, 200, 420, 0.9, C.green], [1026, 890, 380, 0.9, C.lilac], [1050, 300, 330, 1, C.white], [1071, 800, 420, 1, C.green], [1092, 190, 520, 0.9, C.purple], [1110, 880, 560, 0.9, C.green],
];
export const Fireworks: React.FC = () => {
	const f = useCurrentFrame();
	const ref = useRef<HTMLCanvasElement>(null);
	useLayoutEffect(() => {
		const c = ref.current?.getContext('2d');
		if (!c) return;
		c.clearRect(0, 0, 1080, 1920);
		c.globalCompositeOperation = 'lighter';
		c.lineCap = 'round';
		SHOWS.forEach(([at, x, y, k, col], b) => {
			const up = f - (at - 16);
			if (b > 0 && up >= 0 && up < 16) {
				const p = (t: number) => 1 - (1 - t) ** 2;
				const y0 = 1950 + (y - 1950) * p(up / 16), y1 = 1950 + (y - 1950) * p(Math.max(0, up - 3) / 16);
				c.strokeStyle = C.white; c.lineWidth = 6; c.globalAlpha = 0.9;
				c.beginPath(); c.moveTo(x, y1); c.lineTo(x, y0); c.stroke();
			}
			const t = f - at;
			if (t < 0 || t > 46) return;
			const n = Math.round(110 * k);
			const life = 1 - t / 46;
			const g = c.createRadialGradient(x, y, 0, x, y, 520 * k);
			g.addColorStop(0, col); g.addColorStop(1, 'transparent');
			c.globalAlpha = 0.45 * Math.exp(-t / 6); c.fillStyle = g; c.fillRect(0, 0, 1080, 1920);
			for (let i = 0; i < n; i++) {
				const a = (i / n) * Math.PI * 2 + random(`fa${b}${i}`) * 0.2;
				const v = 34 * k * (i % 3 === 0 ? 0.55 : 0.85 + random(`fv${b}${i}`) * 0.35);
				const pos = (u: number): [number, number] => { const d = (v * (1 - Math.exp(-0.085 * u))) / 0.085; return [x + Math.cos(a) * d, y + Math.sin(a) * d + 0.13 * u * u]; };
				const tw = t > 22 && random(`tw${b}${i}${f}`) > 0.6 ? 0.15 : 1;
				c.strokeStyle = i % 3 === 0 ? C.white : col;
				for (let s = 0; s < 4; s++) {
					const u0 = Math.max(0, t - s * 2), u1 = Math.max(0, t - (s + 1) * 2);
					const [ax, ay] = pos(u0), [bx, by] = pos(u1);
					c.beginPath(); c.moveTo(ax, ay); c.lineTo(bx, by);
					c.globalAlpha = life * tw * (0.95 - s * 0.22); c.lineWidth = 5 - s; c.stroke();
					if (s === 0) { c.globalAlpha = life * tw * 0.2; c.lineWidth = 18; c.stroke(); }
				}
			}
		});
	}, [f]);
	return <canvas ref={ref} width={1080} height={1920} style={{position: 'absolute', inset: 0}} />;
};

export const Confetti: React.FC<{at: number; end: number}> = ({at, end}) => {
	const f = useCurrentFrame() - at;
	if (f < 0) return null;
	const op = ci(f, [end - at - 20, end - at], [1, 0]);
	return (
		<AbsoluteFill style={{opacity: op}}>
			{new Array(80).fill(0).map((_, i) => {
				const sx = random(`cx${i}`) * 1080;
				const v = 9 + random(`cv${i}`) * 13;
				const y = ((f * v + random(`cy${i}`) * 500) % 2300) - 260 - (f < 60 ? 300 * (1 - f / 60) : 0);
				const s = 14 + random(`cs${i}`) * 22;
				return <div key={i} style={{position: 'absolute', left: sx + Math.sin(f / 9 + i) * 50, top: y, width: s, height: s * 0.5, background: [C.green, C.purple, C.white, C.lilac][i % 4], transform: `rotate(${f * 7 + i * 50}deg) rotateX(${f * 15 + i * 33}deg)`}} />;
			})}
		</AbsoluteFill>
	);
};
