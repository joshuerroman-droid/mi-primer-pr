import React from 'react';
import {C, TeamId} from './data';

// Capitanes originales dibujados en código. No imitan ningún logo:
// cada uno se distingue por la forma de su casco.
// look: -1 (izquierda) … 0 … 1 (derecha). glow: 0…1. lens: 0…1 (apertura).
export const Avatar: React.FC<{
	id: TeamId;
	size: number;
	look?: number;
	glow?: number;
	lens?: number;
	dim?: number;
}> = ({id, size, look = 0, glow = 0, lens = 0.35, dim = 0}) => {
	const eyeShift = look * 10;
	const tilt = look * 6;
	const g = glow;
	return (
		<svg width={size} height={size} viewBox="0 0 240 240" style={{overflow: 'visible', opacity: 1 - dim * 0.7}}>
			<defs>
				<radialGradient id={`halo-${id}`} cx="50%" cy="45%" r="55%">
					<stop offset="0%" stopColor={g > 0 ? C.green : C.purple} stopOpacity={0.35 + g * 0.35} />
					<stop offset="100%" stopColor={C.black} stopOpacity={0} />
				</radialGradient>
				<linearGradient id={`prism-${id}`} x1="0" y1="0" x2="1" y2="1">
					<stop offset="0%" stopColor={C.white} />
					<stop offset="45%" stopColor={C.purple} />
					<stop offset="100%" stopColor="#2a0f5c" />
				</linearGradient>
				<linearGradient id={`crystal-${id}`} x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#c9a6ff" />
					<stop offset="100%" stopColor={C.purple} />
				</linearGradient>
			</defs>
			<circle cx="120" cy="110" r="120" fill={`url(#halo-${id})`} />
			{/* hombros con chaqueta Neon Rebel */}
			<path d="M30 240 Q40 175 120 170 Q200 175 210 240 Z" fill="#17131f" stroke={C.purple} strokeWidth="3" />
			<path d="M95 172 L120 205 L145 172" fill="none" stroke={g > 0 ? C.green : C.purple} strokeWidth="5" />
			<g transform={`rotate(${tilt} 120 110)`}>
				{id === 'chatgpt' && (
					<>
						{/* Analista: casco de cerámica blanca con lente circular */}
						<ellipse cx="120" cy="105" rx="70" ry="78" fill={C.white} />
						<path d="M58 118 Q120 150 182 118 L176 150 Q120 178 64 150 Z" fill="#d9dce3" />
						<rect x="70" y="80" width="100" height="52" rx="26" fill="#121019" />
						<circle cx={120 + eyeShift} cy="106" r="22" fill="none" stroke={g > 0 ? C.green : C.purple} strokeWidth="5" />
						<circle cx={120 + eyeShift} cy="106" r={4 + lens * 14} fill={g > 0 ? C.green : C.white} opacity={0.95} />
						<circle cx={112 + eyeShift} cy="99" r="3" fill={C.white} opacity="0.7" />
					</>
				)}
				{id === 'gemini' && (
					<>
						{/* Explorador: casco oscuro con visor prismático facetado */}
						<path d="M52 110 Q52 30 120 28 Q188 30 188 110 L178 160 Q120 185 62 160 Z" fill="#1d1830" stroke={C.purple} strokeWidth="3" />
						<polygon points="60,92 180,92 168,132 72,132" fill={`url(#prism-${id})`} />
						<polygon points="60,92 120,92 104,132 72,132" fill={C.white} opacity="0.18" />
						<polygon points="136,92 180,92 168,132 150,132" fill="#000" opacity="0.25" />
						<rect x={92 + eyeShift} y="106" width="18" height="8" rx="3" fill={g > 0 ? C.green : C.white} />
						<rect x={130 + eyeShift} y="106" width="18" height="8" rx="3" fill={g > 0 ? C.green : C.white} />
						<rect x="112" y="20" width="16" height="22" rx="4" fill={C.purple} />
					</>
				)}
				{id === 'claude' && (
					<>
						{/* Investigador: rostro de cristal facetado */}
						<polygon points="120,26 178,60 186,128 150,176 90,176 54,128 62,60" fill={`url(#crystal-${id})`} stroke={C.white} strokeWidth="3" />
						<polygon points="120,26 178,60 120,92 62,60" fill={C.white} opacity="0.22" />
						<polygon points="54,128 90,176 120,140" fill="#000" opacity="0.2" />
						<polygon points="186,128 150,176 120,140" fill={C.white} opacity="0.12" />
						<ellipse cx={98 + eyeShift} cy="108" rx="10" ry="6" fill={g > 0 ? C.green : C.black} />
						<ellipse cx={142 + eyeShift} cy="108" rx="10" ry="6" fill={g > 0 ? C.green : C.black} />
					</>
				)}
			</g>
		</svg>
	);
};
