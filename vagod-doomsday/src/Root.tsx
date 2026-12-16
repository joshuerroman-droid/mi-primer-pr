import React from 'react';
import {Composition} from 'remotion';
import {Doomsday} from './Doomsday';

export const RemotionRoot: React.FC = () => (
	<Composition id="Doomsday" component={Doomsday} durationInFrames={1050} fps={30} width={1080} height={1920} />
);
