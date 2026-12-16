import React from 'react';
import {interpolate, staticFile, useCurrentFrame} from 'remotion';
import {C, TeamId} from './data';
import {CHATGPT_PATH, CLAUDE_COLOR, CLAUDE_PATH, GEMINI_PATH} from './logos';

const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const Logo: React.FC<{id: TeamId; size: number; uid: string}> = ({id, size, uid}) => (
	<>
		{id === 'chatgpt' && (
			<svg viewBox="-0.6 -0.6 29.2 29.2" width={size} height={size}>
				<path d={CHATGPT_PATH} fill={C.white} />
			</svg>
		)}
		{id === 'gemini' && (
			<svg viewBox="0 0 24 24" width={size} height={size}>
				<defs>
					<clipPath id={`gem-${uid}`}>
						<path d={GEMINI_PATH} />
					</clipPath>
				</defs>
				<image href={staticFile('logos/gemini-spark.png')} x="0" y="0" width="24" height="24" clipPath={`url(#gem-${uid})`} preserveAspectRatio="none" />
			</svg>
		)}
		{id === 'claude' && (
			<svg viewBox="0 0 24 24" width={size} height={size}>
				<path d={CLAUDE_PATH} fill={CLAUDE_COLOR} />
			</svg>
		)}
	</>
);

// Avatar: logo oficial en un disco de vidrio oscuro con borde de neón. Flota, gira en 3D y brilla.
// look: -1…1 gira hacia un lado. power: 0 apagado … 1 normal. charge: brillo extra.
export const LogoAvatar: React.FC<{
	id: TeamId;
	size: number;
	look?: number;
	power?: number;
	charge?: number;
	phase?: number;
	won?: boolean;
}> = ({id, size, look = 0, power = 1, charge = 0, phase = 0, won = false}) => {
	const f = useCurrentFrame() + phase;
	const bob = Math.sin(f / 13) * size * 0.03;
	const tiltY = look * 30 + Math.sin(f / 26) * 8;
	const tiltX = Math.sin(f / 19) * 5;
	const breathe = 1 + Math.sin(f / 10) * 0.015 + charge * 0.1;
	const rim = won ? C.green : C.purple;
	const glow = (0.7 + Math.sin(f / 8) * 0.15 + charge * 0.6) * power;
	const sweep = ((f * 2.4) % 300) - 100;
	const wob = id === 'chatgpt' ? Math.sin(f / 18) * 10 : id === 'gemini' ? Math.sin(f / 14) * 14 : Math.sin(f / 16) * 12;
	const pulse = id === 'claude' ? 1 + Math.sin(f / 7) * 0.03 : 1;
	const logoSize = size * 0.5;
	const arc = 2 * Math.PI * 47;

	return (
		<div style={{width: size, height: size, perspective: 1000, position: 'relative', filter: power < 1 ? `grayscale(${1 - power}) brightness(${0.3 + power * 0.7})` : undefined}}>
			<div style={{position: 'absolute', inset: 0, translate: `0px ${bob}px`, transform: `rotateX(${tiltX}deg) rotateY(${tiltY}deg) scale(${breathe})`}}>
				{/* halo */}
				<div style={{position: 'absolute', inset: -size * 0.22, borderRadius: '50%', background: `radial-gradient(circle, ${rim} 0%, transparent 62%)`, opacity: glow * 0.45}} />
				{/* arcos que giran */}
				<svg viewBox="0 0 100 100" width={size} height={size} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
					<circle cx="50" cy="50" r="47" fill="none" stroke={rim} strokeOpacity={0.25} strokeWidth="1" />
					<circle cx="50" cy="50" r="47" fill="none" stroke={rim} strokeWidth="2.2" strokeLinecap="round" strokeDasharray={`${arc * 0.18} ${arc * 0.32}`} transform={`rotate(${f * 2.5} 50 50)`} opacity={power} />
					<circle cx="50" cy="50" r="47" fill="none" stroke={C.white} strokeWidth="1.2" strokeLinecap="round" strokeDasharray={`${arc * 0.05} ${arc * 0.95}`} transform={`rotate(${-f * 1.6 + 120} 50 50)`} opacity={0.8 * power} />
				</svg>
				{/* disco */}
				<div
					style={{
						position: 'absolute',
						inset: size * 0.09,
						borderRadius: '50%',
						background: 'radial-gradient(circle at 32% 25%, #2c2246 0%, #14101f 55%, #09080d 100%)',
						border: `${Math.max(3, size * 0.022)}px solid ${rim}`,
						boxShadow: `0 0 ${size * 0.12}px ${rim}, inset 0 0 ${size * 0.12}px ${rim}66`,
						overflow: 'hidden',
						display: 'flex',
						alignItems: 'center',
						justifyContent: 'center',
					}}
				>
					<div style={{width: logoSize, height: logoSize, rotate: `${wob}deg`, scale: `${pulse}`, filter: `drop-shadow(0 0 ${size * 0.04}px rgba(255,255,255,0.35))`}}>
						<Logo id={id} size={logoSize} uid={`${id}${phase}`} />
					</div>
					{/* reflejo */}
					<div style={{position: 'absolute', top: '-30%', bottom: '-30%', left: `${sweep}%`, width: '22%', background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.28), transparent)', rotate: '22deg'}} />
					{/* brillo de vidrio fijo */}
					<div style={{position: 'absolute', inset: 0, borderRadius: '50%', background: 'linear-gradient(160deg, rgba(255,255,255,0.14) 0%, transparent 40%)'}} />
					{/* destello de carga */}
					<div style={{position: 'absolute', inset: 0, borderRadius: '50%', background: C.green, opacity: interpolate(charge, [0.5, 1], [0, 0.3], cl), mixBlendMode: 'screen'}} />
				</div>
			</div>
		</div>
	);
};
