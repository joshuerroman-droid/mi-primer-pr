import React from 'react';
import {interpolate, staticFile, useCurrentFrame} from 'remotion';
import {C, TeamId} from './data';
import {CHATGPT_PATH, CLAUDE_COLOR, CLAUDE_PATH, GEMINI_PATH} from './logos';

const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Avatar = logo oficial dentro de un núcleo de energía que flota, gira y brilla.
// look: -1…1 gira el núcleo en 3D hacia un lado. power: 0 apagado … 1 normal.
// charge: 0…1 brillo extra (victoria / carga). spin: grados extra de giro.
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
	const bob = Math.sin(f / 11) * size * 0.035;
	const tiltX = Math.sin(f / 17) * 8;
	const tiltY = look * 35 + Math.sin(f / 23) * 10;
	const breathe = 1 + Math.sin(f / 9) * 0.025 + charge * 0.12;
	const ring = won ? C.green : C.purple;
	const glow = (0.55 + Math.sin(f / 7) * 0.15 + charge * 0.6) * power;
	const sweepX = ((f * 3) % 260) - 80; // reflejo que cruza el logo

	// giro propio del logo, distinto para cada uno
	const rot = id === 'chatgpt' ? f * 0.9 : id === 'gemini' ? Math.sin(f / 14) * 18 : f * -0.6;

	const logoSize = size * 0.5;

	return (
		<div style={{width: size, height: size, perspective: 900, position: 'relative', filter: power < 1 ? `grayscale(${1 - power}) brightness(${0.35 + power * 0.65})` : undefined}}>
			<div
				style={{
					position: 'absolute',
					inset: 0,
					transformStyle: 'preserve-3d',
					translate: `0px ${bob}px`,
					rotate: `x ${tiltX}deg`,
					transform: `rotateY(${tiltY}deg) scale(${breathe})`,
				}}
			>
				{/* halo */}
				<div
					style={{
						position: 'absolute',
						inset: -size * 0.18,
						borderRadius: '50%',
						background: `radial-gradient(circle, ${ring}${Math.round(glow * 120).toString(16).padStart(2, '0')} 0%, transparent 65%)`,
					}}
				/>
				{/* anillo orbital */}
				<svg width={size} height={size} viewBox="0 0 200 200" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
					<g transform={`rotate(${f * 2.2} 100 100)`}>
						<ellipse cx="100" cy="100" rx="96" ry="96" fill="none" stroke={ring} strokeWidth="3" strokeDasharray="60 22 8 22" opacity={0.9 * power} />
					</g>
					<g transform={`rotate(${-f * 1.4} 100 100)`}>
						<circle cx="100" cy="4" r="5" fill={won ? C.green : C.white} opacity={power} />
						<circle cx="100" cy="196" r="3.5" fill={C.purple} opacity={power} />
					</g>
				</svg>
				{/* núcleo */}
				<div
					style={{
						position: 'absolute',
						inset: size * 0.1,
						borderRadius: '50%',
						background: 'radial-gradient(circle at 35% 30%, #2a2140 0%, #120f1a 60%, #08070b 100%)',
						border: `${Math.max(2, size * 0.012)}px solid ${ring}`,
						boxShadow: `0 0 ${size * 0.15}px ${ring}aa, inset 0 0 ${size * 0.1}px ${ring}55`,
						overflow: 'hidden',
						display: 'flex',
						alignItems: 'center',
						justifyContent: 'center',
					}}
				>
					<div style={{width: logoSize, height: logoSize, rotate: `${rot}deg`}}>
						{id === 'chatgpt' && (
							<svg viewBox="-0.6 -0.6 29.2 29.2" width={logoSize} height={logoSize}>
								<path d={CHATGPT_PATH} fill={C.white} />
							</svg>
						)}
						{id === 'gemini' && (
							<svg viewBox="0 0 24 24" width={logoSize} height={logoSize}>
								<defs>
									<clipPath id={`gem-clip-${phase}`}>
										<path d={GEMINI_PATH} />
									</clipPath>
								</defs>
								<image href={staticFile('logos/gemini-spark.png')} x="0" y="0" width="24" height="24" clipPath={`url(#gem-clip-${phase})`} preserveAspectRatio="none" />
							</svg>
						)}
						{id === 'claude' && (
							<svg viewBox="0 0 24 24" width={logoSize} height={logoSize}>
								<path d={CLAUDE_PATH} fill={CLAUDE_COLOR} />
							</svg>
						)}
					</div>
					{/* reflejo de luz */}
					<div
						style={{
							position: 'absolute',
							top: '-20%',
							bottom: '-20%',
							left: `${sweepX}%`,
							width: '28%',
							background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.35), transparent)',
							rotate: '20deg',
							mixBlendMode: 'screen',
						}}
					/>
					{/* destello de carga */}
					<div style={{position: 'absolute', inset: 0, borderRadius: '50%', background: C.green, opacity: interpolate(charge, [0.6, 1], [0, 0.35], cl), mixBlendMode: 'screen'}} />
				</div>
			</div>
		</div>
	);
};
