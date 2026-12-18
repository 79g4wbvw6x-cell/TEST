import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { C, FPS, loadFonts } from "./theme";
import { LEAD, SCENES } from "./scenes";
import { SCRIPT } from "./script";
import { DURATIONS, HAS_VOICE } from "./durations";

loadFonts();

const TAIL = 24; // silence après la voix, avant le fondu
const TR = 14; // durée du fondu entre deux scènes
export const voiceFrames = SCRIPT.map((s) => Math.ceil(DURATIONS[s.id] * FPS));
export const sceneFrames = voiceFrames.map((v, i) => LEAD + v + TAIL + (i === SCRIPT.length - 1 ? 40 : 0));
export const EXPLAINER_DURATION = sceneFrames.reduce((a, b) => a + b, 0) - TR * (SCRIPT.length - 1);

const Progress: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: 0, bottom: 0, height: 6, background: C.gold, opacity: 0.85,
      width: `${interpolate(f, [0, EXPLAINER_DURATION], [0, 100])}%` }} />
  );
};

export const Explainer: React.FC = () => (
  <AbsoluteFill style={{ background: C.ink }}>
    <TransitionSeries>
      {SCRIPT.map((s, i) => {
        const Scene = SCENES[i];
        return (
          <React.Fragment key={s.id}>
            <TransitionSeries.Sequence durationInFrames={sceneFrames[i]}>
              <Scene v={voiceFrames[i]} />
              {HAS_VOICE && (
                <Sequence from={LEAD}>
                  <Audio src={staticFile(`explainer/vo/${s.id}.mp3`)} />
                </Sequence>
              )}
            </TransitionSeries.Sequence>
            {i < SCRIPT.length - 1 && (
              <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: TR })} />
            )}
          </React.Fragment>
        );
      })}
    </TransitionSeries>
    <Progress />
  </AbsoluteFill>
);
