import React from "react";
import { Composition } from "remotion";
import { DynamicComp } from "./DynamicComp";
import { MandatZero } from "./MandatZero";
import { Explainer, EXPLAINER_DURATION } from "./Explainer";
import { Teaser, TEASER_DURATION } from "./Motion/Teaser";
import { Presentation, PRESENTATION_DURATION } from "./Motion/Presentation";

const defaultCode = `import { AbsoluteFill } from "remotion";
export const MyAnimation = () => <AbsoluteFill style={{ backgroundColor: "#000" }} />;`;

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="MandatZero"
        component={MandatZero}
        durationInFrames={1800}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="Explainer"
        component={Explainer}
        durationInFrames={EXPLAINER_DURATION}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition id="Presentation" component={Presentation} durationInFrames={PRESENTATION_DURATION} fps={30} width={1920} height={1080} />
      <Composition id="Teaser" component={Teaser} durationInFrames={TEASER_DURATION} fps={30} width={1080} height={1920} defaultProps={{ music: true }} />
      <Composition
        id="DynamicComp"
        component={DynamicComp}
        durationInFrames={180}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{ code: defaultCode }}
        calculateMetadata={({ props }) => ({
          durationInFrames: props.durationInFrames as number,
          fps: props.fps as number,
        })}
      />
    </>
  );
};
