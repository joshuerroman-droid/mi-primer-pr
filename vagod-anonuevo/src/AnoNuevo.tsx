import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame} from 'remotion';
import {BODY} from './fonts';
import voz from './voz.json';
import {BACK, Backdrop, C, Camera, Center, ci} from './base';
import {Calzon, Enero, Hook, Lista, LoMismo, Manzana, Menos, Pide, Uvas} from './escenas1';
import {Cuenta, Feliz, Fiesta, Logo, Tools, YaViene} from './escenas2';

// Frases que ya aparecen como titular gigante: no llevan subtítulo
const SIN = new Set([2, 10, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]);

const Subs: React.FC<{v: 'a' | 'b'}> = ({v}) => {
	const f = useCurrentFrame();
	const list = voz[v];
	const i = list.findIndex((p, j) => !SIN.has(j) && f >= p.at * 30 - 1 && f < Math.min(p.end * 30 + 6, j + 1 < list.length ? list[j + 1].at * 30 - 1 : 9999));
	if (i < 0) return null;
	const p = list[i];
	const cur = p.words.reduce((a, w, j) => (f >= w.t * 30 ? j : a), 0);
	return (
		<Center y={1385} w={940} style={{lineHeight: 1.3}}>
			<div style={{display: 'inline-block', background: '#0B0B0FC8', borderRadius: 34, padding: '14px 26px'}}>
			{p.words.map((w, j) => (
				<span key={j} style={{display: 'inline-block', margin: '0 3px', padding: '0 13px', borderRadius: 16, fontFamily: BODY, fontWeight: 800, fontSize: 62, color: j === cur ? C.black : C.white, background: j === cur ? C.green : 'transparent', WebkitTextStroke: j === cur ? '0px' : '10px #0B0B0F', paintOrder: 'stroke fill', opacity: j <= cur ? 1 : 0.5, scale: `${j === cur ? ci(f, [w.t * 30, w.t * 30 + 4], [0.8, 1], BACK) : 1}`}}>{w.w}</span>
			))}
			</div>
		</Center>
	);
};

export const AnoNuevo: React.FC<{voz: 'a' | 'b'}> = ({voz: v}) => (
	<AbsoluteFill style={{background: C.black, overflow: 'hidden'}}>
		<Camera>
			<Backdrop />
			<Hook /><Lista /><LoMismo /><Uvas /><Calzon /><Manzana /><Enero /><Pide /><Menos /><Tools /><YaViene /><Cuenta />
			<Fiesta />
			<Feliz /><Logo />
		</Camera>
		<Subs v={v} />
		<Audio src={staticFile('audio/fondo.wav')} volume={0.75} />
		<Audio src={staticFile(`audio/voz-${v}.wav`)} volume={1} />
	</AbsoluteFill>
);
