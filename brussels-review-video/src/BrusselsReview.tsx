import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
  Sequence,
} from "remotion";

// ── Scene 1: full-bleed headline sweep ──────────────────────────────────────

const HeadlineScene: React.FC = () => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();

  const lines = ["Europe.", "Democracy.", "Accountability."];

  return (
    <AbsoluteFill
      style={{
        background: "linear-gradient(135deg, #0a0a0f 0%, #0d1b2a 100%)",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        paddingLeft: 100,
        gap: 16,
      }}
    >
      {/* thin gold rule */}
      <div
        style={{
          width: interpolate(frame, [10, 50], [0, 320], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
          height: 3,
          background: "#c9a84c",
          marginBottom: 24,
        }}
      />

      {lines.map((text, i) => {
        const delay = i * 14;
        const opacity = interpolate(frame - delay, [0, 18], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
        const y = spring({
          frame: frame - delay,
          fps,
          config: { damping: 16, stiffness: 90, mass: 0.7 },
          from: 50,
          to: 0,
        });
        return (
          <div
            key={text}
            style={{
              opacity,
              transform: `translateY(${y}px)`,
              fontSize: 88,
              fontFamily: "'Georgia', 'Times New Roman', serif",
              fontWeight: 700,
              color: i === 0 ? "#ffffff" : i === 1 ? "#e8e8e8" : "#c9a84c",
              letterSpacing: "-1px",
              lineHeight: 1,
            }}
          >
            {text}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ── Scene 2: masthead reveal ─────────────────────────────────────────────────

const MastheadScene: React.FC = () => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();

  const logoOpacity = interpolate(frame, [0, 25], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const logoScale = spring({
    frame,
    fps,
    config: { damping: 18, stiffness: 60, mass: 1 },
    from: 0.85,
    to: 1,
  });

  const subtitleY = spring({
    frame: frame - 20,
    fps,
    config: { damping: 14, stiffness: 80 },
    from: 30,
    to: 0,
  });
  const subtitleOpacity = interpolate(frame - 20, [0, 20], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const dividerWidth = interpolate(frame - 30, [0, 30], [0, 480], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const tagOpacity = interpolate(frame - 50, [0, 20], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        background: "#f5f0e8",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: 0,
      }}
    >
      {/* masthead */}
      <div
        style={{
          opacity: logoOpacity,
          transform: `scale(${logoScale})`,
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontSize: 96,
            fontFamily: "'Georgia', 'Times New Roman', serif",
            fontWeight: 700,
            color: "#1a1a1a",
            letterSpacing: "-2px",
            lineHeight: 1,
          }}
        >
          The Brussels Review
        </div>
      </div>

      {/* subtitle */}
      <div
        style={{
          opacity: subtitleOpacity,
          transform: `translateY(${subtitleY}px)`,
          marginTop: 16,
          fontSize: 22,
          fontFamily: "'Georgia', 'Times New Roman', serif",
          fontStyle: "italic",
          color: "#555",
          letterSpacing: "1px",
        }}
      >
        Independent Coverage of European Affairs
      </div>

      {/* gold rule */}
      <div
        style={{
          marginTop: 32,
          width: dividerWidth,
          height: 2,
          background: "linear-gradient(90deg, transparent, #c9a84c, transparent)",
        }}
      />

      {/* url */}
      <div
        style={{
          opacity: tagOpacity,
          marginTop: 20,
          fontSize: 18,
          fontFamily: "monospace",
          color: "#888",
          letterSpacing: "2px",
        }}
      >
        thebrusselsreview.com
      </div>
    </AbsoluteFill>
  );
};

// ── Scene 3: closing statement ───────────────────────────────────────────────

const ClosingScene: React.FC = () => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();

  const bgOpacity = interpolate(frame, [0, 20], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const textY = spring({
    frame: frame - 10,
    fps,
    config: { damping: 14, stiffness: 70 },
    from: 40,
    to: 0,
  });
  const textOpacity = interpolate(frame - 10, [0, 20], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const ctaOpacity = interpolate(frame - 35, [0, 20], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // pulse border
  const pulse = interpolate(
    Math.sin((frame / 30) * Math.PI),
    [-1, 1],
    [0.5, 1]
  );

  return (
    <AbsoluteFill
      style={{
        opacity: bgOpacity,
        background: "#0d1b2a",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: 40,
      }}
    >
      <div
        style={{
          opacity: textOpacity,
          transform: `translateY(${textY}px)`,
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontSize: 52,
            fontFamily: "'Georgia', 'Times New Roman', serif",
            fontWeight: 700,
            color: "#ffffff",
            letterSpacing: "-0.5px",
          }}
        >
          Stay Informed.
        </div>
        <div
          style={{
            fontSize: 52,
            fontFamily: "'Georgia', 'Times New Roman', serif",
            fontWeight: 400,
            fontStyle: "italic",
            color: "#c9a84c",
            marginTop: 8,
          }}
        >
          Stay Independent.
        </div>
      </div>

      <div
        style={{
          opacity: ctaOpacity,
          border: `2px solid rgba(201,168,76,${pulse})`,
          padding: "18px 48px",
          borderRadius: 2,
        }}
      >
        <span
          style={{
            fontSize: 20,
            fontFamily: "'Georgia', 'Times New Roman', serif",
            color: "#c9a84c",
            letterSpacing: "3px",
            textTransform: "uppercase" as const,
          }}
        >
          Read Today's Edition
        </span>
      </div>
    </AbsoluteFill>
  );
};

// ── Root composition ─────────────────────────────────────────────────────────

export const BrusselsReviewVideo: React.FC = () => {
  return (
    <AbsoluteFill>
      {/* Scene 1: 0–90 frames (3 s) */}
      <Sequence durationInFrames={90}>
        <HeadlineScene />
      </Sequence>

      {/* Scene 2: 80–200 frames (cross-fade starts at 80) */}
      <Sequence from={80} durationInFrames={120}>
        <MastheadScene />
      </Sequence>

      {/* Scene 3: 190–300 frames */}
      <Sequence from={190} durationInFrames={110}>
        <ClosingScene />
      </Sequence>
    </AbsoluteFill>
  );
};
