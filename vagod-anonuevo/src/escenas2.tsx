import React from 'react';
import {AbsoluteFill, Easing, Img, staticFile, useCurrentFrame} from 'remotion';
import {BODY, HEAD} from './fonts';
import {BACK, Big, C, CX, CY, Center, Confetti, Fireworks, IN, OUT, Rays, Ring, S, Scene, Shards, beat, ci, sp} from './base';

const body = (size: number, weight = 800, color: string = C.white): React.CSSProperties => ({fontFamily: BODY, fontWeight: weight, fontSize: size, color});

// ---------- Ilustraciones de las tarjetas ----------
const Star: React.FC<{s: number; color: string; style?: React.CSSProperties}> = ({s, color, style}) => (
	<svg width={s} height={s} viewBox="-50 -50 100 100" style={{position: 'absolute', ...style}}><path d="M0 -50 Q7 -7 50 0 Q7 7 0 50 Q-7 7 -50 0 Q-7 -7 0 -50Z" fill={color} /></svg>
);
const ArtIA: React.FC<{f: number}> = ({f}) => (
	<div style={{position: 'absolute', inset: 0}}>
		<div style={{position: 'absolute', right: 40, top: 40, padding: '22px 34px', borderRadius: '34px 34px 6px 34px', background: C.purple, ...body(38)}}>Hazme el resumen</div>
		<div style={{position: 'absolute', left: 40, top: 160, right: 70, padding: 34, borderRadius: '34px 34px 34px 6px', background: '#ffffff18'}}>
			{[1, 0.86, 0.95, 0.6].map((w, i) => <div key={i} style={{height: 26, borderRadius: 13, marginTop: i ? 20 : 0, width: `${w * 100 * ci((f % 45) - i * 6, [0, 9], [0, 1])}%`, background: i === 3 ? C.green : C.white}} />)}
		</div>
		<Star s={150 + beat(f) * 40} color={C.green} style={{right: 26, bottom: 20, rotate: `${f * 4}deg`}} />
		<Star s={70} color={C.white} style={{right: 200, bottom: 24, rotate: `${-f * 6}deg`}} />
	</div>
);
const ArtCurso: React.FC<{f: number}> = ({f}) => (
	<div style={{position: 'absolute', inset: 40, borderRadius: 34, background: `linear-gradient(135deg,${C.purple},#3b0fa0)`, overflow: 'hidden'}}>
		{[0, 1, 2].map((i) => <div key={i} style={{position: 'absolute', left: '50%', top: '42%', width: 170, height: 170, margin: -85, borderRadius: '50%', border: `6px solid ${C.white}`, scale: `${1 + (((f + i * 10) % 30) / 30) * 1.6}`, opacity: 1 - ((f + i * 10) % 30) / 30}} />)}
		<div style={{position: 'absolute', left: '50%', top: '42%', width: 170, height: 170, margin: -85, borderRadius: '50%', background: C.white, scale: `${1 + beat(f) * 0.12}`}}><svg viewBox="0 0 100 100"><path d="M40 28 L74 50 L40 72Z" fill={C.purple} stroke={C.purple} strokeWidth={6} strokeLinejoin="round" /></svg></div>
		<div style={{position: 'absolute', left: 36, right: 36, bottom: 40, height: 20, borderRadius: 10, background: '#ffffff44'}}><div style={{width: `${((f * 2.1) % 100)}%`, height: 20, borderRadius: 10, background: C.green}} /></div>
	</div>
);
const ArtBot: React.FC<{f: number}> = ({f}) => {
	const blink = f % 26 < 3 ? 0.1 : 1;
	return (
		<svg viewBox="-300 -240 600 480" style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}}>
			<g transform={`translate(0 ${20 - Math.abs(Math.sin(f / 4.8)) * 34}) rotate(${Math.sin(f / 4.8) * 6})`}>
				<path d="M0 -130 V-185" stroke={C.white} strokeWidth={12} /><circle cy={-196} r={22 + beat(f) * 10} fill={C.green} />
				<rect x={-165} y={-130} width={330} height={240} rx={74} fill={C.purple} stroke={C.white} strokeWidth={10} />
				<rect x={-125} y={-88} width={250} height={150} rx={52} fill={C.black} />
				{[-55, 55].map((x) => <ellipse key={x} cx={x + Math.sin(f / 9) * 9} cy={-22} rx={24} ry={32 * blink} fill={C.green} />)}
				<path d="M-32 26 Q0 48 32 26" stroke={C.green} strokeWidth={9} fill="none" strokeLinecap="round" />
				<rect x={-90} y={120} width={180} height={96} rx={36} fill={C.purple} stroke={C.white} strokeWidth={10} />
				<path d={`M-92 150 Q-170 ${150 + Math.sin(f / 2) * 26} -180 ${90 + Math.sin(f / 2) * 60}`} stroke={C.white} strokeWidth={24} fill="none" strokeLinecap="round" /><path d={`M92 150 Q170 ${150 - Math.sin(f / 2) * 26} 180 ${90 - Math.sin(f / 2) * 60}`} stroke={C.white} strokeWidth={24} fill="none" strokeLinecap="round" />
			</g>
			{[0, 1].map((i) => { const u = (f + i * 15) % 30; return <g key={i} transform={`translate(${i ? 215 : -215} ${60 - u * 7}) scale(${ci(u, [0, 6], [0, 1], BACK)})`} opacity={ci(u, [20, 30], [1, 0])}><rect x={-52} y={-34} width={104} height={64} rx={24} fill={i ? C.green : C.white} /><path d="M-22 -2 L-6 13 L24 -16" stroke={C.black} strokeWidth={10} fill="none" strokeLinecap="round" strokeLinejoin="round" /></g>; })}
		</svg>
	);
};
const CARDS = [{t: 'HERRAMIENTAS\nDE IA', A: ArtIA, at: 556}, {t: 'CURSOS', A: ArtCurso, at: 601}, {t: 'BOTS', A: ArtBot, at: 631}];

export const Tools: React.FC = () => {
	const f = useCurrentFrame();
	const carousel = ci(f, [595, 606], [0, 1], Easing.inOut(Easing.cubic)) + ci(f, [625, 636], [0, 1], Easing.inOut(Easing.cubic));
	const all = sp(f - 657, 13, 120);
	return (
		<Scene from={S.tools} to={S.viene} enter="zoom" exit="zoom" tilt={1.3}>
			<AbsoluteFill style={{perspective: 1700, perspectiveOrigin: `${CX}px ${CY}px`}}>
				<div style={{position: 'absolute', left: CX, top: CY, transformStyle: 'preserve-3d'}}>
					{CARDS.map((c, i) => {
						const rel = i - carousel;
						const a = rel * 62 * (1 - all);
						const rad = (a * Math.PI) / 180;
						const x = Math.sin(rad) * 900 * (1 - all) + (i - 1) * 318 * all;
						const z = (Math.cos(rad) - 1) * 900 * (1 - all);
						const y = all * (150 - Math.abs(Math.sin(f / 4.77 + i * 0.7)) * 70);
						const s = 1 - all * 0.62;
						const two = c.t.includes('\n');
						return (
							<div key={c.t} style={{position: 'absolute', left: -390, top: -460, width: 780, height: 920, borderRadius: 64, overflow: 'hidden', background: 'linear-gradient(165deg,#2b1656,#130b22)', border: `7px solid ${Math.abs(rel) < 0.5 || all > 0.5 ? C.green : C.purple}`, boxSizing: 'border-box', boxShadow: `0 60px 120px #000c, 0 0 80px ${C.purple}99`, transform: `translate3d(${x}px,${y}px,${z}px) rotateY(${a * 0.9 + Math.sin(f / 13 + i) * 9 * (1 - all)}deg) rotate(${Math.sin(f / 9 + i) * (2 + all * 3)}deg) scale(${s})`, opacity: ci(Math.abs(rel) * (1 - all), [1.2, 1.8], [1, 0])}}>
								<div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 590}}><c.A f={f - c.at + 60} /></div>
								<div style={{position: 'absolute', left: 0, right: 0, top: two ? 655 : 660, textAlign: 'center', fontFamily: HEAD, fontWeight: 900, fontSize: two ? 60 : 122, lineHeight: 1.1, whiteSpace: 'pre', color: C.white}}>{c.t}</div>
								<div style={{position: 'absolute', top: -200, bottom: -200, width: 150, left: ((f * 30 + i * 300) % 1900) - 500, rotate: '18deg', background: 'linear-gradient(90deg,transparent,#ffffff30,transparent)'}} />
							</div>
						);
					})}
				</div>
			</AbsoluteFill>
			{f >= 657 && (
				<Center y={450} w={1080}>
					<div>{'QUE CHAMBEEN'.split('').map((c, i) => <Big key={i} size={88} depth={12} style={{transform: `translateY(${Math.sin(f / 4 + i * 0.6) * 9}px) scale(${ci(f, [659 + i, 666 + i], [0, 1], BACK)})`}}>{c}</Big>)}</div>
					<Big size={176} color={C.green} side="#4f7a00" style={{marginTop: 22, scale: `${ci(f, [674, 681], [3, 1], BACK)}`, opacity: ci(f, [674, 676], [0, 1])}}>ELLOS</Big>
				</Center>
			)}
			{CARDS.map((c) => <Shards key={c.at} at={c.at} n={22} v={30} life={20} />)}
		</Scene>
	);
};

// ---------- Ya viene ----------
export const YaViene: React.FC = () => {
	const f = useCurrentFrame();
	const t = f - S.viene;
	return (
		<Scene from={S.viene} to={S.cuenta} enter="back" exit="cut" tilt={2}>
			{[-3, -2, -1, 1, 2, 3, 4].map((i) => {
				const u = i + Math.sin(t / 5) * 0.25;
				return <Center key={i} y={CY - 80 + u * 215} w={1600} style={{left: CX - 800 + Math.sin(t / 4 + i) * 90, scale: `${1 - Math.abs(i) * 0.1}`, opacity: 1 - Math.abs(i) * 0.2}}><span style={{fontFamily: HEAD, fontWeight: 900, fontSize: 168, lineHeight: 1, whiteSpace: 'nowrap', color: '#150a2b', paintOrder: 'stroke fill', WebkitTextStroke: `10px ${i % 2 ? C.lilac : C.green}`}}>YA VIENE</span></Center>;
			})}
			<Center y={CY - 85} w={1080} style={{transform: `rotate(${t < 17 ? -5 : 5}deg) scale(${1 + 0.35 * Math.exp(-(t % 18) / 3) + t * 0.004})`}}>
				<Big size={126} color={t < 18 ? C.green : C.white} side={C.purple} glow={C.black}>¡YA VIENE!</Big>
			</Center>
		</Scene>
	);
};

// ---------- 5, 4, 3, 2, 1 ----------
const NUM = [
	{bg: C.black, fg: C.white, side: C.purple, ray: C.purple},
	{bg: C.purple, fg: C.black, side: C.green, ray: '#5512d6'},
	{bg: C.black, fg: C.green, side: C.purple, ray: '#3b0fa0'},
	{bg: C.purple, fg: C.white, side: C.black, ray: '#9d63ff'},
	{bg: C.green, fg: C.black, side: C.purple, ray: '#d4ff80'},
];
export const Cuenta: React.FC = () => {
	const f = useCurrentFrame();
	if (f < S.cuenta || f >= S.feliz) return null;
	const k = Math.floor((f - S.cuenta) / 30);
	const t = (f - S.cuenta) % 30;
	const n = NUM[k];
	const prev = k ? NUM[k - 1].bg : C.black;
	const s = ci(t, [0, 6], [0.15, 1], BACK) * (1 + t * 0.006) * ci(t, [24, 30], [1, 6], IN);
	const rot = ci(t, [0, 9], [k % 2 ? 100 : -100, 0], OUT);
	return (
		<AbsoluteFill style={{background: prev}}>
			<AbsoluteFill style={{background: n.bg, clipPath: `circle(${ci(t, [0, 8], [0, 1300], OUT)}px at 50% ${CY}px)`}}>
				<Rays color={n.ray} speed={k % 2 ? -2.2 : 2.2} op={0.9} n={18} />
				<div style={{position: 'absolute', left: CX - 1200, top: CY - 1200, width: 2400, height: 2400, borderRadius: '50%', opacity: 0.2, background: `conic-gradient(${n.fg} ${(t / 30) * 360}deg, transparent 0)`}} />
				{[0, 1, 2, 3].map((i) => { const u = ((t / 30 + i / 4) % 1); return <div key={i} style={{position: 'absolute', left: CX - 900 * u, top: CY - 900 * u, width: 1800 * u, height: 1800 * u, borderRadius: '50%', border: `${10 + u * 20}px solid ${n.fg}`, opacity: 0.28 * (1 - u), boxSizing: 'border-box'}} />; })}
				<svg width={1080} height={1080} viewBox="-540 -540 1080 1080" style={{position: 'absolute', left: 0, top: CY - 540}}><circle r={480} fill="none" stroke={n.fg} strokeWidth={22} strokeDasharray={3016} strokeDashoffset={3016 * (t / 30)} transform="rotate(-90)" strokeLinecap="round" /></svg>
				<Center y={CY - 330} w={1080} style={{transform: `rotate(${rot + Math.sin(f / 3) * 2}deg) scale(${s})`, opacity: ci(t, [26, 30], [1, 0])}}>
					<Big size={660} color={n.fg} side={n.side} depth={52} glow="rgba(0,0,0,.35)">{5 - k}</Big>
				</Center>
				<Shards at={S.cuenta + k * 30} n={26} v={40} colors={[n.fg, n.side, C.white]} life={24} />
			</AbsoluteFill>
		</AbsoluteFill>
	);
};

// ---------- Feliz 2027 ----------
export const Feliz: React.FC = () => {
	const f = useCurrentFrame();
	const t = f - S.feliz;
	const six = f - 922;
	const sev = f - 926;
	return (
		<Scene from={S.feliz} to={S.logo} enter="cut" exit="zoom" tilt={1.4}>
			<Rays color={C.purple} op={0.75} speed={1.1} />
			<Center y={440} w={1080}>
				{'¡FELIZ'.split('').map((c, i) => <Big key={i} size={196} depth={20} glow={C.purple} style={{transform: `translateY(${Math.sin(f / 4.77 + i * 0.7) * 14}px) scale(${ci(t, [i, i + 7], [4, 1], BACK)})`, opacity: ci(t, [i, i + 2], [0, 1])}}>{c}</Big>)}
			</Center>
			<Center y={760} w={1080}>
				<div style={{position: 'relative', display: 'inline-block', scale: `${ci(t, [3, 11], [0.2, 0.88], BACK) * (1 + beat(f) * 0.04)}`}}>
					{'202'.split('').map((c, i) => <Big key={i} size={300} color={C.green} side="#4f7a00" depth={36} glow={C.purple} style={{transform: `translateY(${Math.sin(f / 5 + i) * 12}px) rotate(${Math.sin(f / 8 + i) * 3}deg)`}}>{c}</Big>)}
					<span style={{position: 'relative', display: 'inline-block', width: 262, height: 300, verticalAlign: 'top'}}>
						{six < 26 && <Big size={300} color={C.white} depth={36} style={{position: 'absolute', left: 0, top: 0, transform: six > 0 ? `translate(${six * 17}px,${-six * 15 + six * six * 3}px) rotate(${six * 17}deg)` : `rotate(${Math.sin(f * 1.7) * 7}deg)`}}>6</Big>}
						{sev > -7 && <Big size={300} color={C.green} side="#4f7a00" depth={36} glow={C.purple} style={{position: 'absolute', left: 0, top: 0, transform: `translateY(${ci(sev, [-7, 0], [-1300, 0], IN) + (sev > 0 ? Math.sin(f / 5 + 3) * 12 : 0)}px) rotate(${ci(sev, [-7, 0, 5], [40, -7, 0])}deg) scaleY(${ci(sev, [0, 2, 7], [0.7, 1.12, 1])})`}}>7</Big>}
					</span>
				</div>
			</Center>
			<Img src={staticFile('logo/corona.png')} style={{position: 'absolute', width: 1000, left: 178, top: ci(f, [940, 952], [-900, 412], Easing.bounce), rotate: `${Math.sin(f / 7) * 3}deg`, transformOrigin: '72% 30%'}} />
			<Ring at={926} x={870} y={920} color={C.green} /><Shards at={926} x={870} y={920} n={50} v={40} />
			<Ring at={900} color={C.white} w={120} />
		</Scene>
	);
};

// ---------- Cierre con el logo oficial armado por piezas ----------
export const Logo: React.FC = () => {
	const f = useCurrentFrame();
	if (f < S.logo - 3) return null;
	const L = 960;
	const layer = (n: string, style: React.CSSProperties) => <Img src={staticFile(`logo/${n}.png`)} style={{position: 'absolute', inset: 0, width: L, height: L, ...style}} />;
	const word = (txt: string, at: number, size: number, y: number, color: string, side: string) => (
		<Center y={y} w={1080}>{txt.split('').map((c, i) => <Big key={i} size={size} color={color} side={side} style={{marginRight: c === ' ' ? size * 0.22 : 0, transform: `translateY(${(1 - sp(f - at - i, 11, 200)) * 260 + Math.sin(f / 5 + i * 0.5) * 6}px) rotate(${(1 - sp(f - at - i)) * 40}deg)`, opacity: ci(f - at - i, [0, 3], [0, 1])}}>{c}</Big>)}</Center>
	);
	const cta = sp(f - 1096, 9, 190);
	return (
		<AbsoluteFill style={{opacity: ci(f, [987, 992], [0, 1]), transformOrigin: `${CX}px ${CY}px`, scale: `${1 + (f - 990) * 0.0003}`}}>
			<AbsoluteFill style={{background: `radial-gradient(620px 560px at 540px 690px, ${C.black}f2 35%, transparent 100%)`}} />
			<div style={{position: 'absolute', left: CX - L / 2 + 8, top: 690 - L * 0.452, width: L, height: L, transform: `rotate(${Math.sin(f / 21) * 1.2}deg) scale(${1 + beat(f) * 0.015})`}}>
				{layer('v', {translate: `${ci(f, [989, 995], [-1100, 0], IN)}px 0`, scale: `${ci(f, [995, 998, 1003], [1, 1.07, 1])}`})}
				{layer('g', {translate: `${ci(f, [996, 1002], [1100, 0], IN)}px 0`, scale: `${ci(f, [1002, 1005, 1010], [1, 1.07, 1])}`})}
				{layer('orbita', {clipPath: `inset(0 ${ci(f, [1003, 1014], [100, 0], OUT)}% 0 0)`})}
				{layer('corona', {translate: `0 ${ci(f, [1008, 1026], [-1100, 0], Easing.bounce)}px`})}
			</div>
			<Shards at={1017} x={690} y={560} n={26} v={24} life={26} />
			<div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920}}>
				{word('MENOS ESFUERZO.', 1032, 76, 1015, C.white, C.purple)}
				{word('MÁS GOD.', 1072, 138, 1130, C.green, '#4f7a00')}
			</div>
			<Center y={1335} style={{scale: `${cta * (1 + beat(f) * 0.03)}`, rotate: `${Math.sin(f / 6) * 1.5}deg`}}>
				<span style={{display: 'inline-block', background: C.white, borderRadius: 60, padding: '24px 46px', ...body(44, 800, C.black), boxShadow: `0 0 60px ${C.purple}`}}>Comenta tu propósito para el 2027</span>
			</Center>
		</AbsoluteFill>
	);
};
export const Fiesta: React.FC = () => { const f = useCurrentFrame(); return f < S.feliz - 16 ? null : <><Fireworks /><Confetti at={S.feliz} end={1010} /></>; };
