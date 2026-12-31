import React from 'react';
import {AbsoluteFill, Easing, random, useCurrentFrame} from 'remotion';
import {BODY, HEAD} from './fonts';
import {BACK, Big, C, CX, CY, Center, IN, OUT, Ring, S, Scene, Shards, beat, ci, sp} from './base';

const body = (size: number, weight = 800, color: string = C.white): React.CSSProperties => ({fontFamily: BODY, fontWeight: weight, fontSize: size, color});

// ---------- 1. El reloj y el 2026 que se cae ----------
export const Hook: React.FC = () => {
	const f = useCurrentFrame();
	const R = 455;
	const min = ci(f, [0, 52], [-150, 0], Easing.inOut(Easing.quad));
	return (
		<Scene from={0} to={S.list} enter="cut" exit="zoom">
			<svg width={1080} height={1200} viewBox="-540 -600 1080 1200" style={{position: 'absolute', left: 0, top: CY - 600, scale: `${1 + beat(f) * 0.02}`}}>
				<circle r={R} fill="#0b0b0fcc" stroke={C.purple} strokeWidth={16} style={{filter: `drop-shadow(0 0 30px ${C.purple})`}} />
				<circle r={R - 30} fill="none" stroke={C.lilac} strokeWidth={3} strokeDasharray="4 22" transform={`rotate(${f * 1.5})`} />
				{new Array(60).fill(0).map((_, i) => {
					const on = i * 6 >= 360 + min || i === 0;
					return <line key={i} y1={-R + 46} y2={-R + (i % 5 ? 66 : 94)} stroke={on ? C.green : C.white} strokeWidth={i % 5 ? 4 : 11} opacity={i % 5 ? 0.6 : 1} transform={`rotate(${i * 6})`} strokeLinecap="round" />;
				})}
				<path d={`M0 0 L0 ${-R + 100}`} stroke={C.green} strokeWidth={5} transform={`rotate(${f * 24})`} />
				<path d={`M0 30 L0 ${-R + 130}`} stroke={C.white} strokeWidth={16} strokeLinecap="round" transform={`rotate(${min})`} />
				<path d="M0 30 L0 -225" stroke={C.white} strokeWidth={24} strokeLinecap="round" transform={`rotate(${min / 12})`} />
			</svg>
			<Center y={CY - 150} w={1080}>
				{'2026'.split('').map((d, i) => {
					const t = f - 34 - i * 4;
					const fall = t > 0 ? t * t * 2.1 : 0;
					const shake = f < 34 + i * 4 ? Math.sin(f * 2.1 + i * 2) * ci(f, [4, 34], [1, 9]) : 0;
					return (
						<Big key={i} size={292} color={C.white} depth={34} glow="rgba(0,0,0,.9)" style={{transform: `translate(${shake + (t > 0 ? t * (i - 1.5) * 6 : 0)}px, ${Math.sin(f / 6 + i) * 12 + fall}px) rotate(${(t > 0 ? t * (i % 2 ? 4 : -5) : Math.sin(f / 7 + i * 1.7) * 4)}deg)`}}>
							{d}
						</Big>
					);
				})}
			</Center>
		</Scene>
	);
};

// ---------- 2. Lista de propósitos ----------
const ITEMS = ['Ir al gym', 'Ahorrar', 'Aprender a usar IA', 'Dormir temprano', 'No dejar todo al final'];
export const Lista: React.FC = () => {
	const f = useCurrentFrame();
	const t = f - S.list;
	const inn = sp(t, 13, 110);
	const st = f - 114;
	const drop = ci(t, [6, 40], [-700, -40], Easing.out(Easing.back(1.4)));
	return (
		<Scene from={S.list} to={S.same} enter="zoom" exit="left">
			<AbsoluteFill style={{perspective: 1400, perspectiveOrigin: `${CX}px ${CY}px`}}>
				<div style={{position: 'absolute', left: CX - 420, top: 400, width: 840, height: 900, borderRadius: 48, background: 'linear-gradient(160deg,#22123f,#120b20)', border: `5px solid ${C.purple}`, boxShadow: `0 60px 120px #000c, 0 0 70px ${C.purple}77`, transform: `rotateY(${(1 - inn) * 95 + Math.sin(f / 16) * 9}deg) rotateX(${Math.cos(f / 19) * 7}deg) rotate(${st > 0 ? -3 * Math.exp(-st / 5) * Math.cos(st) : 0}deg)`}}>
					<div style={{padding: '52px 60px'}}>
						<div style={{fontFamily: HEAD, fontWeight: 900, fontSize: 53, color: C.white, whiteSpace: 'nowrap'}}>PROPÓSITOS 2026</div>
						<div style={{height: 20, borderRadius: 10, background: '#ffffff1c', marginTop: 26, position: 'relative', overflow: 'hidden'}}>
							<div style={{position: 'absolute', inset: 0, width: 180, background: `linear-gradient(90deg,transparent,${C.lilac}88,transparent)`, left: ((t * 26) % 1100) - 200}} />
						</div>
						<div style={{...body(30, 700, C.lilac), marginTop: 14, textAlign: 'right'}}>0 de 5 cumplidos</div>
						{ITEMS.map((it, i) => {
							const a = t - 8 - i * 6;
							return (
								<div key={it} style={{display: 'flex', alignItems: 'center', gap: 30, marginTop: 36, opacity: ci(a, [0, 4], [0, 1]), transform: `translateX(${(1 - sp(a, 12)) * 400}px)`}}>
									<div style={{width: 62, height: 62, borderRadius: 16, border: `6px solid ${C.lilac}`, rotate: `${Math.sin(f / 5 + i) * 5}deg`, flexShrink: 0}} />
									<div style={{...body(48, 800), whiteSpace: 'nowrap'}}>{it}</div>
								</div>
							);
						})}
					</div>
					<svg width={330} height={330} style={{position: 'absolute', right: 0, top: 0, opacity: ci(t, [12, 30], [0, 0.55])}} viewBox="0 0 330 330" fill="none" stroke={C.white} strokeWidth={3}>
						{[0, 22, 45, 68, 90].map((a) => <line key={a} x1={330} y1={0} x2={330 - 300 * Math.cos((a * Math.PI) / 180)} y2={300 * Math.sin((a * Math.PI) / 180)} />)}
						{[90, 160, 230].map((r) => <path key={r} d={[0, 22, 45, 68, 90].map((a, i) => { const x = 330 - r * Math.cos((a * Math.PI) / 180), y = r * Math.sin((a * Math.PI) / 180); return i ? `Q ${330 - r * 0.86 * Math.cos(((a - 11) * Math.PI) / 180)} ${r * 0.86 * Math.sin(((a - 11) * Math.PI) / 180)} ${x} ${y}` : `M${x} ${y}`; }).join(' ')} />)}
					</svg>
				</div>
			</AbsoluteFill>
			<svg width={200} height={1100} style={{position: 'absolute', left: 800, top: drop, transformOrigin: '100px 0', rotate: `${Math.sin(f / 9) * 5}deg`}}>
				<line x1={100} y1={0} x2={100} y2={800} stroke={C.white} strokeWidth={3} />
				{[-1, 1].map((s) => [0, 1, 2, 3].map((i) => <path key={`${s}${i}`} d={`M100 ${815 + i * 12} q ${s * 42} ${-46 + i * 16} ${s * 74} ${10 + i * 20 + Math.sin(f / 2 + i) * 8}`} stroke={C.lilac} strokeWidth={9} fill="none" strokeLinecap="round" />))}
				<circle cx={100} cy={835} r={42} fill={C.black} stroke={C.purple} strokeWidth={5} />
				<circle cx={86} cy={832} r={11} fill={C.white} /><circle cx={114} cy={832} r={11} fill={C.white} /><circle cx={86 + Math.sin(f / 5) * 4} cy={834} r={5} /><circle cx={114 + Math.sin(f / 5) * 4} cy={834} r={5} />
			</svg>
			{st >= -5 && (
				<Center y={790} style={{transform: `rotate(-11deg) scale(${ci(st, [-5, 0, 3, 7], [5, 0.92, 1.07, 1])})`, opacity: ci(st, [-5, -2], [0, 1])}}>
					<span style={{display: 'inline-block', padding: '26px 48px', border: `14px solid ${C.white}`, borderRadius: 30, background: C.purple, fontFamily: HEAD, fontWeight: 900, fontSize: 118, color: C.white, boxShadow: '0 40px 90px #000d'}}>INTACTA</span>
				</Center>
			)}
			<Shards at={114} y={860} colors={[C.white, C.lilac, C.purple]} n={36} v={26} life={22} />
		</Scene>
	);
};

// ---------- 3. Todos los años lo mismo ----------
export const LoMismo: React.FC = () => {
	const f = useCurrentFrame();
	const t = f - S.same;
	const pos = ci(t, [2, 44], [0, 6], Easing.inOut(Easing.cubic));
	const H = 300;
	return (
		<Scene from={S.same} to={S.grapes} enter="left" exit="zoom">
			<div style={{position: 'absolute', left: -500, top: 0, width: 2080, height: 1920, rotate: '-9deg'}}>
				{new Array(11).fill(0).map((_, i) => (
					<div key={i} style={{position: 'absolute', top: i * 176 - 20, left: (i % 2 ? -1 : 1) * t * 11 - 400, whiteSpace: 'nowrap', fontFamily: HEAD, fontWeight: 900, fontSize: 128, color: '#150a2b', paintOrder: 'stroke fill', WebkitTextStroke: `8px ${i % 3 ? C.purple : C.lilac}`, opacity: 0.6}}>
						LO MISMO LO MISMO LO MISMO LO MISMO
					</div>
				))}
			</div>
			<div style={{position: 'absolute', left: CX - 470, top: CY - H / 2 - 30, width: 940, height: H + 60, borderRadius: 60, background: C.purple, boxShadow: `0 40px 100px #000d, 0 0 90px ${C.purple}`, overflow: 'hidden', rotate: `${Math.sin(t / 8) * 2}deg`}}>
				{['2020', '2021', '2022', '2023', '2024', '2025', '2026'].map((y, i) => (
					<div key={y} style={{position: 'absolute', left: 0, right: 0, top: 30 + (i - pos) * H + 28, textAlign: 'center', transform: `rotateX(${(i - pos) * 50}deg)`, filter: t > 8 && t < 38 ? 'blur(2px)' : undefined}}>
						<Big size={246} side={C.deep} depth={18}>{y}</Big>
					</div>
				))}
				<AbsoluteFill style={{background: `linear-gradient(${C.black}cc,transparent 28%,transparent 72%,${C.black}cc)`}} />
			</div>
		</Scene>
	);
};

// ---------- 4. Doce uvas en forma de reloj ----------
export const Uvas: React.FC = () => {
	const f = useCurrentFrame();
	const t = f - S.grapes;
	const n = Math.min(12, Math.max(0, Math.floor((t - 1) / 1.7) + 1));
	return (
		<Scene from={S.grapes} to={S.calzon} enter="zoom" exit="zoom" tilt={2}>
			<div style={{position: 'absolute', left: CX, top: CY, rotate: `${t * 1.3 - 16}deg`}}>
				{new Array(12).fill(0).map((_, i) => {
					const a = ((i + 1) * 30 - 90) * (Math.PI / 180);
					const s = sp(t - 1 - i * 1.7, 8, 260);
					return (
						<div key={i} style={{position: 'absolute', left: Math.cos(a) * 385 - 92, top: Math.sin(a) * 385 - 92, width: 184, height: 184, scale: `${s}`, rotate: `${-t * 1.3 + 16}deg`}}>
							<div style={{position: 'absolute', inset: 0, borderRadius: '50%', background: `radial-gradient(circle at 34% 28%, #fff 0 5%, #d7b8ff 9%, ${C.purple} 44%, #35108a 88%)`, boxShadow: `0 16px 40px #000a, 0 0 34px ${C.purple}`}} />
							<svg viewBox="0 0 100 60" width={100} style={{position: 'absolute', left: 64, top: -34}}><path d="M10 55 Q12 25 30 12" stroke="#5c8f00" strokeWidth={9} fill="none" strokeLinecap="round" /><path d="M28 18 Q60 -10 92 18 Q58 44 28 18" fill={C.green} /></svg>
						</div>
					);
				})}
			</div>
			<Center y={CY - 150}><Big size={280} color={C.green} side="#4f7a00" depth={24} style={{scale: `${1 + 0.18 * Math.exp(-((t - 1) % 1.7))}`}}>{n}</Big></Center>
		</Scene>
	);
};

// ---------- 5. Calzón amarillo ----------
export const Calzon: React.FC = () => {
	const f = useCurrentFrame();
	const t = f - S.calzon;
	const sw = Math.sin(t / 3.2) * 13 * Math.exp(-t / 45);
	const w = (k: number) => Math.sin(t / 2.4 + k) * 16;
	return (
		<Scene from={S.calzon} to={S.maleta} enter="back" exit="up" tilt={1.5}>
			<div style={{position: 'absolute', left: CX - 1400, top: CY - 1400, width: 2800, height: 2800, borderRadius: '50%', rotate: `${t * 2}deg`, background: 'repeating-conic-gradient(#FFD60A 0 9deg, transparent 9deg 18deg)', opacity: 0.34, maskImage: 'radial-gradient(circle,#000 8%,transparent 55%)'}} />
			<svg width={1080} height={1000} viewBox="0 0 1080 1000" style={{position: 'absolute', left: 0, top: 390, overflow: 'visible'}}>
				<path d={`M-200 40 Q540 ${210 + Math.sin(t / 3) * 20} 1280 40`} stroke={C.white} strokeWidth={9} fill="none" />
				<g transform={`translate(540 125) rotate(${sw}) scale(${0.3 + 0.7 * sp(t, 8, 190)})`}>
					<path d={`M-330 10 Q0 50 330 10 L${318 + w(0)} 190 Q${170 + w(1)} 235 ${92 + w(2)} 455 Q${w(2)} 490 ${-92 + w(2)} 455 Q${-170 + w(1)} 235 ${-318 + w(0)} 190 Z`} fill="#FFD60A" stroke="#E0A800" strokeWidth={10} strokeLinejoin="round" style={{filter: 'drop-shadow(0 40px 40px #000a)'}} />
					<path d="M-330 10 Q0 50 330 10 L327 66 Q0 108 -327 66 Z" fill="#FFF3A6" />
					<path d={`M${-300 + w(0)} 190 Q${-150 + w(1)} 235 ${-78 + w(2)} 440 M${300 + w(0)} 190 Q${150 + w(1)} 235 ${78 + w(2)} 440`} stroke="#E0A800" strokeWidth={8} fill="none" strokeDasharray="16 12" />
					<g transform={`translate(${w(1) / 2} 225) scale(${1 + beat(f) * 0.25})`}><path d="M-60 -20 L-34 26 L0 -44 L34 26 L60 -20 L48 62 L-48 62 Z" fill={C.purple} /></g>
					{[-240, 240].map((x) => <rect key={x} x={x - 15} y={-32} width={30} height={92} rx={9} fill={C.green} />)}
				</g>
			</svg>
			{new Array(9).fill(0).map((_, i) => {
				const u = (t + i * 5) % 26;
				return <div key={i} style={{position: 'absolute', left: 120 + random(`l${i}`) * 740, top: 1190 - u * 26, fontFamily: HEAD, fontWeight: 900, fontSize: 44, color: i % 2 ? '#FFD60A' : C.white, opacity: ci(u, [0, 5, 18, 26], [0, 1, 1, 0]), scale: `${ci(u, [0, 6], [0.3, 1], BACK)}`}}>+1 suerte</div>;
			})}
		</Scene>
	);
};

// ---------- 6. La vuelta a la manzana (literal) ----------
const Maleta: React.FC<{f: number}> = ({f}) => (
	<svg width={250} height={300} viewBox="0 0 250 300" style={{overflow: 'visible'}}>
		<g transform={`translate(0 ${-Math.abs(Math.sin(f / 1.7)) * 16}) rotate(${Math.sin(f / 1.7) * 6} 125 250)`}>
			<path d="M85 70 V8 H165 V70" fill="none" stroke={C.white} strokeWidth={13} strokeLinejoin="round" />
			<rect x={22} y={62} width={206} height={196} rx={32} fill={C.purple} stroke={C.white} strokeWidth={8} />
			<path d="M75 66 V254 M175 66 V254" stroke={C.deep} strokeWidth={13} />
			<circle cx={103} cy={142} r={15} fill={C.white} /><circle cx={149} cy={142} r={15} fill={C.white} /><circle cx={107} cy={145} r={7} /><circle cx={153} cy={145} r={7} />
			<ellipse cx={126} cy={190} rx={15} ry={12 + Math.sin(f / 1.7) * 7} fill={C.black} />
			<rect x={184} y={90} width={56} height={36} rx={7} fill={C.green} rotate={10} />
		</g>
		{[70, 182].map((x) => <g key={x} transform={`translate(${x} 276) rotate(${f * 40})`}><circle r={21} fill={C.black} stroke={C.green} strokeWidth={9} /><path d="M-14 0 H14" stroke={C.white} strokeWidth={5} /></g>)}
	</svg>
);
export const Manzana: React.FC = () => {
	const f = useCurrentFrame();
	const t = f - S.maleta;
	const ang = ci(t, [0, 62], [0.6, 0.6 + Math.PI * 5]);
	const at = (a: number) => ({x: CX + Math.cos(a) * 400, y: CY + 175 + Math.sin(a) * 150, d: Math.sin(a)});
	const p = at(ang);
	const laps = Math.min(3, 1 + Math.floor((ang - 0.6) / (Math.PI * 2)));
	const suit = (
		<>
			{[1, 2, 3, 4, 5].map((i) => { const q = at(ang - i * 0.13); return <div key={i} style={{position: 'absolute', left: q.x - 24, top: q.y + 80 - i * 5, width: 48, height: 48, borderRadius: '50%', background: C.white, opacity: 0.35 - i * 0.055, scale: `${0.5 + i * 0.25}`}} />; })}
			<div style={{position: 'absolute', left: p.x - 125, top: p.y - 170, scale: `${0.95 + p.d * 0.3} `, transform: `scaleX(${p.d > 0 ? -1 : 1})`}}><Maleta f={f} /></div>
		</>
	);
	return (
		<Scene from={S.maleta} to={S.enero} enter="up" exit="zoom" tilt={1.4}>
			<svg width={1080} height={700} viewBox="0 0 1080 700" style={{position: 'absolute', left: 0, top: CY - 130}}><ellipse cx={540} cy={390} rx={400} ry={150} fill="none" stroke={C.lilac} strokeWidth={8} strokeDasharray="34 26" strokeDashoffset={-t * 6} /></svg>
			{p.d < 0 && suit}
			<svg width={640} height={700} viewBox="-320 -350 640 700" style={{position: 'absolute', left: CX - 320, top: CY - 360, transformOrigin: '320px 640px', transform: `scale(${sp(t - 2, 9, 180)}) rotate(${Math.sin(t / 6) * 4}deg) scaleY(${1 + beat(f) * 0.04})`}}>
				<defs><radialGradient id="mz" cx="34%" cy="28%"><stop offset="0" stopColor="#F2FFD0" /><stop offset=".28" stopColor={C.green} /><stop offset="1" stopColor="#4B7A00" /></radialGradient></defs>
				<path d="M0 -170 Q-10 -250 40 -310" stroke="#5b3a1a" strokeWidth={26} fill="none" strokeLinecap="round" />
				<path d="M20 -235 Q110 -340 220 -270 Q140 -170 20 -235" fill={C.green} stroke="#4B7A00" strokeWidth={7} />
				<path d="M0 -165 C-90 -235 -290 -190 -285 20 C-280 200 -150 325 -60 310 C-20 300 20 300 60 310 C150 325 280 200 285 20 C290 -190 90 -235 0 -165Z" fill="url(#mz)" style={{filter: 'drop-shadow(0 30px 40px #000a)'}} />
				{[-90, 90].map((x) => <g key={x}><circle cx={x} cy={10} r={42} fill={C.white} /><circle cx={x + Math.cos(ang) * 20} cy={10 + Math.sin(ang) * 14} r={20} fill={C.black} /></g>)}
				<path d={`M-50 110 Q0 ${95 + Math.sin(t / 4) * 14} 50 110`} stroke={C.black} strokeWidth={14} fill="none" strokeLinecap="round" />
			</svg>
			{p.d >= 0 && suit}
			<Center y={330}><span style={{display: 'inline-block', background: C.white, color: C.black, fontFamily: HEAD, fontWeight: 900, fontSize: 60, padding: '18px 44px', borderRadius: 60, rotate: `${Math.sin(t / 5) * 3}deg`, scale: `${1 + 0.25 * Math.exp(-((t % 25) / 4))}`}}>VUELTA {laps}</span></Center>
		</Scene>
	);
};

// ---------- 7. Enero: avalancha de tareas a mano ----------
const TASKS = ['Responder uno por uno', 'Copiar y pegar', 'Resumen a mano', 'Pasar datos al Excel', 'Buscar el archivo', 'Escribir el correo', 'Hacer las diapos', 'Corregir otra vez', 'Leer 40 páginas', 'Armar el informe'];
export const Enero: React.FC = () => {
	const f = useCurrentFrame();
	const t = f - S.enero;
	if (f < S.enero - 3 || f >= 462) return null;
	const suck = ci(f, [435, 458], [0, 1], IN);
	const page = ci(t, [24, 36], [0, 1], IN);
	const man = f - 414;
	return (
		<AbsoluteFill>
			<AbsoluteFill style={{perspective: 1500, perspectiveOrigin: `${CX}px 400px`, opacity: 1 - ci(t, [33, 37], [0, 1])}}>
				<div style={{position: 'absolute', left: CX - 390, top: 430, width: 780, height: 820, borderRadius: 50, background: C.white, overflow: 'hidden', boxShadow: '0 60px 120px #000d', transformOrigin: '50% 0', transform: `translateY(${(1 - sp(t + 3, 11, 200)) * -1500 + page * 900}px) rotate(${Math.sin(f / 5) * 2 + page * 38}deg) rotateX(${page * -60}deg)`}}>
					<div style={{height: 210, background: C.purple, textAlign: 'center', paddingTop: 48, fontFamily: HEAD, fontWeight: 900, fontSize: 104, color: C.white, lineHeight: 1}}>ENERO</div>
					<div style={{textAlign: 'center', fontFamily: HEAD, fontWeight: 900, fontSize: 380, lineHeight: 1, marginTop: 95, color: C.black, scale: `${1 + beat(f) * 0.06}`}}>{Math.min(31, Math.max(1, Math.floor((t - 6) * 1.4)))}</div>
				</div>
			</AbsoluteFill>
			{new Array(34).fill(0).map((_, i) => {
				const at = 356 + Math.pow(i / 34, 0.8) * 66;
				const q = f - at;
				if (q < 0) return null;
				const tx = ((i * 0.618) % 1) * 580;
				const ty = 1560 - (i % 17) * 88 - random(`ty${i}`) * 60;
				const fall = ci(q, [0, 8], [0, 1], IN);
				const boun = q > 8 ? Math.exp(-(q - 8) / 4) * Math.sin((q - 8) * 1.1) * 26 : 0;
				const x0 = tx, y0 = -260 + (ty + 260) * fall - boun;
				const a = suck * (6 + i * 0.2);
				const dx = x0 + 230 - CX, dy = y0 + 60 - CY, k = 1 - suck;
				const x = CX + (dx * Math.cos(a) - dy * Math.sin(a)) * k, y = CY + (dx * Math.sin(a) + dy * Math.cos(a)) * k;
				const late = f > 395 ? Math.sin(f * 1.9 + i) * 4 : 0;
				return (
					<div key={i} style={{position: 'absolute', left: x - 230 + late, top: y - 60, width: 500, height: 124, borderRadius: 26, background: i % 4 === 0 ? C.purple : i % 4 === 2 ? C.white : '#22143d', border: `4px solid ${i % 4 === 2 ? C.white : C.lilac}`, boxShadow: '0 20px 40px #000a', rotate: `${(random(`r${i}`) - 0.5) * 34 + suck * 300}deg`, scale: `${1 - suck * 0.96}`, display: 'flex', alignItems: 'center', gap: 20, padding: '0 24px', boxSizing: 'border-box'}}>
						<div style={{width: 58, height: 58, borderRadius: 29, background: '#ff3b5c', color: C.white, ...body(34, 800), display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>{(i * 7) % 90 + 9}</div>
						<div style={{...body(34, 800, i % 4 === 2 ? C.black : C.white), whiteSpace: 'nowrap'}}>{TASKS[i % TASKS.length]}</div>
					</div>
				);
			})}
			{man >= -2 && suck < 1 && (
				<Center y={CY - 190} style={{transform: `rotate(-6deg) scale(${ci(man, [-2, 4], [3.4, 1], BACK) * (1 - suck)})`}}>
					<Big size={132} style={{display: 'block'}}>TODO</Big>
					<Big size={186} color={C.white} depth={22}>A MANO</Big>
				</Center>
			)}
		</AbsoluteFill>
	);
};

// ---------- 8. Pide algo distinto ----------
export const Pide: React.FC = () => {
	const f = useCurrentFrame();
	const t = f - 446;
	if (t < 0 || f >= 516) return null;
	const txt = 'menos esfuerzo';
	const n = Math.floor(ci(f, [455, 496], [0, txt.length]));
	const inn = sp(t, 12, 130);
	const cx = ci(f, [486, 503], [1100, 868], OUT), cy = ci(f, [486, 503], [1500, 985], OUT);
	const press = ci(f, [505, 508, 510], [1, 0.75, 1]);
	const gone = ci(f, [508, 514], [0, 1], IN);
	return (
		<AbsoluteFill style={{opacity: 1 - gone, scale: `${1 + (f - 446) * 0.0018 + gone * 1.5}`, transformOrigin: `${CX}px ${CY}px`}}>
			<Center y={560} style={{opacity: ci(t, [0, 8], [0, 1]), translate: `0 ${(1 - inn) * 80}px`}}><span style={{fontFamily: HEAD, fontWeight: 700, fontSize: 62, color: C.white, lineHeight: 1.2}}>Este 2027<br />quiero…</span></Center>
			<div style={{position: 'absolute', left: CX - 465, top: 800, width: 930, height: 250, borderRadius: 60, padding: 6, boxSizing: 'border-box', scale: `${inn}`, background: `conic-gradient(from ${f * 9}deg, ${C.purple}, ${C.green}, ${C.purple}, ${C.white}, ${C.purple})`, boxShadow: `0 0 ${70 + Math.sin(f / 5) * 25}px ${C.purple}`}}>
				<div style={{width: '100%', height: '100%', borderRadius: 54, background: '#150d26', position: 'relative'}}>
					<div style={{position: 'absolute', left: 50, top: 78, ...body(72, 800), whiteSpace: 'pre'}}>{txt.slice(0, n)}<span style={{color: C.green, opacity: f % 14 < 8 ? 1 : 0}}>|</span></div>
					<div style={{position: 'absolute', right: 30, bottom: 28, width: 104, height: 104, borderRadius: 52, background: n >= txt.length ? C.green : '#4b3a70', scale: `${press}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><svg width={56} height={56} viewBox="0 0 56 56"><path d="M28 48 V10 M10 27 L28 9 L46 27" stroke={C.black} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></div>
				</div>
			</div>
			<svg width={110} height={130} viewBox="0 0 44 52" style={{position: 'absolute', left: cx, top: cy, scale: `${press}`, transformOrigin: '0 0'}}><path d="M3 3 L3 40 L13 31 L20 47 L28 43 L21 28 L35 28 Z" fill={C.white} stroke={C.black} strokeWidth={3} strokeLinejoin="round" /></svg>
		</AbsoluteFill>
	);
};

export const Menos: React.FC = () => {
	const f = useCurrentFrame();
	const t = f - S.menos;
	return (
		<Scene from={S.menos} to={S.tools} enter="cut" exit="zoom" tilt={1.6}>
			{t >= 0 && <AbsoluteFill style={{background: C.green, scale: '1.3', clipPath: `circle(${ci(t, [0, 12], [0, 1500], OUT)}px at 50% 45%)`}} />}
			<div style={{position: 'absolute', left: CX - 1500, top: CY - 1500, width: 3000, height: 3000, borderRadius: '50%', rotate: `${t * 1.6}deg`, opacity: ci(t, [4, 12], [0, 0.32]), background: 'repeating-conic-gradient(#fff 0 8deg, transparent 8deg 20deg)', maskImage: 'radial-gradient(circle,#000,transparent 60%)'}} />
			<Center y={CY - 210} w={1080}>
				<div>{'MENOS'.split('').map((c, i) => <Big key={i} size={192} color={C.black} side={C.purple} depth={20} glow="transparent" style={{transform: `translateY(${Math.sin(f / 4 + i * 0.8) * 14}px) scale(${ci(t, [i, i + 7], [3.5, 1], BACK)}) rotate(${Math.sin(f / 6 + i) * 3}deg)`, opacity: ci(t, [i, i + 2], [0, 1])}}>{c}</Big>)}</div>
				<div style={{marginTop: 34}}>{'ESFUERZO'.split('').map((c, i) => <Big key={i} size={134} color={C.white} side={C.purple} depth={18} glow="transparent" style={{transform: `translateY(${Math.sin(f / 4 + i * 0.7 + 2) * 12}px) scale(${ci(t, [7 + i, 14 + i], [3.5, 1], BACK)})`, opacity: ci(t, [7 + i, 9 + i], [0, 1])}}>{c}</Big>)}</div>
			</Center>
			<Ring at={510} color={C.purple} /><Ring at={515} color={C.white} w={40} />
			<Shards at={510} n={60} v={48} colors={[C.purple, C.black, C.white]} />
		</Scene>
	);
};
