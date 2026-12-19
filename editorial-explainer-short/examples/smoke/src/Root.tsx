import React from 'react';
import {Composition} from 'remotion';
import {EditorialSmoke} from './EditorialSmoke';

export const RemotionRoot: React.FC = () => (
  <Composition
    id="EditorialSmoke"
    component={EditorialSmoke}
    durationInFrames={150}
    fps={30}
    width={1080}
    height={1920}
  />
);
