import {makeScene2D, Rect, Txt, Circle} from '@motion-canvas/2d';
import {createRef, all, waitFor} from '@motion-canvas/core';

// 5s smoke scene, core tokens (draft §3.6): bg #0A0F1E, text #E8ECF4, accent teal #2DD4BF
export default makeScene2D(function* (view) {
  view.fill('#0A0F1E');
  const title = createRef<Txt>();
  const box = createRef<Rect>();
  const dot = createRef<Circle>();
  view.add(
    <Txt
      ref={title}
      text="Message queues"
      fontSize={96}
      fontFamily="Inter, sans-serif"
      fill="#E8ECF4"
      opacity={0}
      y={-260}
    />,
  );
  view.add(
    <Rect
      ref={box}
      width={640}
      height={280}
      radius={24}
      fill="#131C33"
      stroke="#2DD4BF"
      lineWidth={6}
      y={120}
      scale={0}
    />,
  );
  view.add(<Circle ref={dot} width={80} height={80} fill="#2DD4BF" y={120} x={-500} opacity={0} />);

  yield* title().opacity(1, 0.8); // 0.0-0.8
  yield* box().scale(1, 0.6); // 0.8-1.4
  yield* all(dot().opacity(1, 0.3), dot().position.x(0, 1.6)); // 1.4-3.0
  yield* dot().position.x(500, 1.0); // 3.0-4.0
  yield* waitFor(1.0); // 4.0-5.0
});
