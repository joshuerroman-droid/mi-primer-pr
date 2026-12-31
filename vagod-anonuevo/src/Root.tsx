import React from 'react';
import {Composition} from 'remotion';
import {AnoNuevo} from './AnoNuevo';

export const RemotionRoot: React.FC = () => (
	<>
		<Composition id="AnoNuevo" component={AnoNuevo} defaultProps={{voz: 'a' as const}} durationInFrames={1140} fps={30} width={1080} height={1920} />
		<Composition id="AnoNuevoElevenLabs" component={AnoNuevo} defaultProps={{voz: 'b' as const}} durationInFrames={1140} fps={30} width={1080} height={1920} />
	</>
);
