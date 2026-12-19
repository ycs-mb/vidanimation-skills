import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';

// Editorial tokens + draft §5 fixes: 24px dot grid, 3px border / 6px shadow,
// caption right:140, presenter width 360 right:140 bottom:160 (x 580-940).
const COLORS = {
  paper: '#F7F5F0',
  dot: '#D8D3C8',
  ink: '#141414',
  white: '#FFFFFF',
  crimson: '#C82829',
  green: '#1E8E3E',
  slate: '#6B6860',
};

export const EditorialSmoke: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const cardScale = spring({frame: frame - 30, fps, config: {damping: 14, stiffness: 220}});
  const secondChunk = frame >= 75;
  const pose = secondChunk ? 'THUMBS_UP' : 'POINT_UP';

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.paper,
        backgroundImage: `radial-gradient(${COLORS.dot} 2px, transparent 2px)`,
        backgroundSize: '24px 24px',
        fontFamily: 'Inter, sans-serif',
        color: COLORS.ink,
      }}
    >
      {/* Caption zone y 140-420, hinge word in crimson italic serif */}
      <div
        style={{
          position: 'absolute',
          top: 160,
          left: 72,
          right: 140,
          fontSize: 60,
          lineHeight: 1.18,
          fontWeight: 800,
          letterSpacing: '-0.02em',
        }}
      >
        {secondChunk ? (
          <>
            Keep the{' '}
            <span style={{color: COLORS.crimson, fontFamily: 'Georgia, serif', fontStyle: 'italic'}}>
              simple
            </span>{' '}
            system.
          </>
        ) : (
          <>
            Stop adding{' '}
            <span style={{color: COLORS.crimson, fontFamily: 'Georgia, serif', fontStyle: 'italic'}}>
              more
            </span>{' '}
            tools.
          </>
        )}
      </div>

      {/* Middle stage prompt card */}
      <div
        style={{
          position: 'absolute',
          top: 560,
          left: 72,
          width: 820,
          transform: `scale(${cardScale})`,
          transformOrigin: 'left top',
          backgroundColor: COLORS.white,
          border: `3px solid ${COLORS.ink}`,
          boxShadow: `6px 6px 0px ${COLORS.ink}`,
          borderRadius: 16,
          padding: 36,
        }}
      >
        <div style={{display: 'flex', justifyContent: 'space-between', marginBottom: 16}}>
          <span style={{color: COLORS.crimson, fontWeight: 800, fontSize: 24}}>01</span>
          <span
            style={{
              border: `2px solid ${COLORS.ink}`,
              borderRadius: 8,
              padding: '4px 14px',
              fontSize: 20,
              fontWeight: 700,
            }}
          >
            COPY PROMPT
          </span>
        </div>
        <div style={{fontSize: 34, fontWeight: 800, marginBottom: 12}}>One desk, three binders</div>
        <div style={{fontSize: 28, lineHeight: 1.4, color: '#2E2E2E'}}>
          Route every task to a single owner, then check the loop once a day.
        </div>
        {secondChunk && (
          <div style={{marginTop: 20, color: COLORS.green, fontWeight: 800, fontSize: 26}}>
            SAVED
          </div>
        )}
      </div>

      {/* Presenter placeholder (no external assets): CSS figure, §5 geometry */}
      <div
        style={{
          position: 'absolute',
          right: 140,
          bottom: 160,
          width: 360,
          height: 560,
          border: `3px solid ${COLORS.ink}`,
          boxShadow: `6px 6px 0px ${COLORS.ink}`,
          borderRadius: 16,
          backgroundColor: COLORS.white,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 24,
        }}
      >
        <div
          style={{
            width: 160,
            height: 160,
            borderRadius: '50%',
            border: `3px solid ${COLORS.ink}`,
            backgroundColor: COLORS.paper,
          }}
        />
        <div style={{width: 220, height: 140, border: `3px solid ${COLORS.ink}`, borderRadius: 24}} />
        <div style={{fontSize: 26, fontWeight: 800, color: COLORS.slate}}>{pose}</div>
      </div>
    </AbsoluteFill>
  );
};
