import "./index.css";
import { Composition } from "remotion";
import { BrusselsReviewVideo } from "./BrusselsReview";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="BrusselsReview"
        component={BrusselsReviewVideo}
        durationInFrames={300}
        fps={30}
        width={1920}
        height={1080}
      />
    </>
  );
};
