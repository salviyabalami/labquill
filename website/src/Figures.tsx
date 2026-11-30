import { useEffect, useRef, useState } from "react";
import "./figures.css";

const scenes = [
  ["Response surface", "z = f(x, y)"],
  ["Trapezoidal quadrature", "f(x) = x²"],
  ["Exponential decay", "N(t) = N₀e⁻ᵏᵗ"],
  ["Synthetic measurements", "x̄ ± s"],
];

const samples = Array.from({ length: 29 }, (_, i) => -1 + i / 14);
const grid = samples.map((y) =>
  samples.map((x) => ({
    x,
    y,
    z:
      Math.exp(-((x - 0.17) ** 2 / 0.17 + (y + 0.01) ** 2 / 0.43)) +
      0.44 * Math.exp(-((x + 0.52) ** 2 / 0.095 + (y + 0.38) ** 2 / 0.13)),
  })),
);

function ResponseSurface({ playing }: { playing: boolean }) {
  const elapsed = useRef(0);
  const [phase, setPhase] = useState(0);
  useEffect(() => {
    if (!playing) return;
    let frame: number;
    let last = performance.now();
    function tick(time: number) {
      if (time - last >= 32) {
        elapsed.current += time - last;
        last = time;
        setPhase(elapsed.current / 1000);
      }
      frame = requestAnimationFrame(tick);
    }
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [playing]);

  // Both depth axes stay positive for this orbit, so rows can be drawn back to front.
  const angle = 0.64 + 0.3 * Math.sin(phase * 0.23);
  const c = Math.cos(angle),
    s = Math.sin(angle);
  function project(x: number, y: number, z: number) {
    return [230 + 136 * (x * c - y * s), 187 + 51 * (x * s + y * c) - 128 * z];
  }
  const rows = grid.map((row) =>
    row.map(({ x, y, z }) =>
      project(x, y, z)
        .map((v) => v.toFixed(1))
        .join(","),
    ),
  );
  return (
    <svg
      viewBox="0 0 460 286"
      role="img"
      aria-label="Projected wireframe of a smooth two-peak response surface"
    >
      <g className="response-mesh" strokeLinejoin="round">
        {rows.slice(1).map((row, i) => {
          const previous = rows[i];
          const outline =
            "M" + previous.join("L") + "L" + [...row].reverse().join("L") + "Z";
          const crosslines = row
            .map((p, j) => "M" + previous[j] + "L" + p)
            .join("");
          return (
            <g key={i}>
              <path className="mesh-strip" d={outline} />
              <path className="mesh-cross" d={crosslines} />
            </g>
          );
        })}
      </g>
      {[
        [1.14, 0.66, "x"],
        [0.67, 1.15, "y"],
      ].map(([x, y, label]) => {
        const [px, py] = project(Number(x), Number(y), 0);
        return (
          <text key={label} x={px} y={py + 10} className="plot-type">
            {label}
          </text>
        );
      })}
    </svg>
  );
}

const plotFrame = { left: 56, right: 410, top: 40, bottom: 224 };

type PlotProps = {
  xMax: number;
  yMin?: number;
  yMax: number;
  xTicks: number[];
  yTicks: number[];
  xLabel: string;
  yLabel: string;
  description: string;
  children: (
    x: (v: number) => number,
    y: (v: number) => number,
  ) => React.ReactNode;
};
function Plot({
  xMax,
  yMin = 0,
  yMax,
  xTicks,
  yTicks,
  xLabel,
  yLabel,
  description,
  children,
}: PlotProps) {
  const { left, right, top, bottom } = plotFrame;
  const x = (value: number) => left + (value / xMax) * (right - left);
  const y = (value: number) =>
    bottom - ((value - yMin) / (yMax - yMin)) * (bottom - top);
  return (
    <svg viewBox="0 0 460 286" role="img" aria-label={description}>
      {yTicks.map((v) => (
        <g key={v}>
          <line
            className="plot-grid"
            x1={left}
            x2={right}
            y1={y(v)}
            y2={y(v)}
          />
          <text
            className="plot-type"
            x={left - 10}
            y={y(v) + 4}
            textAnchor="end"
          >
            {v}
          </text>
        </g>
      ))}
      <path className="plot-axis" d={`M${left} ${top}V${bottom}H${right}`} />
      {xTicks.map((v) => (
        <g key={v}>
          <line
            className="plot-axis"
            x1={x(v)}
            x2={x(v)}
            y1={bottom}
            y2={bottom + 4}
          />
          <text
            className="plot-type"
            x={x(v)}
            y={bottom + 20}
            textAnchor="middle"
          >
            {v}
          </text>
        </g>
      ))}
      {children(x, y)}
      <text className="plot-type" x={left} y={top - 12}>
        {yLabel}
      </text>
      <text className="plot-type" x={right} y={bottom + 42} textAnchor="end">
        {xLabel}
      </text>
    </svg>
  );
}

function Trapezoids({
  positions,
  heights,
  x,
  y,
}: {
  positions: number[];
  heights: number[];
  x: (v: number) => number;
  y: (v: number) => number;
}) {
  return (
    <>
      {positions.slice(1).map((v, i) => (
        <path
          className="plot-trapezoid"
          key={i}
          d={`M${x(positions[i])} ${y(0)}V${y(heights[i])}L${x(v)} ${y(heights[i + 1])}V${y(0)}Z`}
        />
      ))}
      {positions.map((v, i) => (
        <circle
          className="plot-point"
          key={v}
          cx={x(v)}
          cy={y(heights[i])}
          r="3.3"
        />
      ))}
    </>
  );
}

function Quadrature() {
  const xs = [0, 1, 2, 3, 4];
  return (
    <Plot
      xMax={4}
      yMax={16}
      xTicks={xs}
      yTicks={[0, 4, 8, 12, 16]}
      xLabel="x"
      yLabel="f(x)"
      description="Four unit-width trapezoids approximate the area beneath x squared from zero to four."
    >
      {(x, y) => (
        <>
          <Trapezoids
            positions={xs}
            heights={xs.map((v) => v * v)}
            x={x}
            y={y}
          />
          <polyline
            className="plot-curve"
            points={Array.from(
              { length: 81 },
              (_, i) => `${x(i / 20)},${y((i / 20) ** 2)}`,
            ).join(" ")}
          />
        </>
      )}
    </Plot>
  );
}
function Decay() {
  return (
    <Plot
      xMax={6}
      yMax={1}
      xTicks={[0, 2, 4, 6]}
      yTicks={[0, 0.25, 0.5, 0.75, 1]}
      xLabel="time (s)"
      yLabel="N / N₀"
      description="Exponential decay with a half-life of two seconds. The fraction remaining is one eighth at six seconds."
    >
      {(x, y) => (
        <>
          <polyline
            className="plot-curve"
            points={Array.from(
              { length: 121 },
              (_, i) => `${x(i / 20)},${y(2 ** (-i / 40))}`,
            ).join(" ")}
          />
          {[0, 2, 4, 6].map((t) => (
            <circle
              className="plot-point"
              key={t}
              cx={x(t)}
              cy={y(2 ** (-t / 2))}
              r="3.7"
            />
          ))}
        </>
      )}
    </Plot>
  );
}

const readings = [9.62, 10.12, 9.79, 10.45, 9.84, 10.28, 9.94, 9.96];
const mean = readings.reduce((sum, v) => sum + v, 0) / readings.length;
const deviation = Math.sqrt(
  readings.reduce((sum, v) => sum + (v - mean) ** 2, 0) / (readings.length - 1),
);
function Measurements() {
  return (
    <Plot
      xMax={8.5}
      yMin={9.4}
      yMax={10.6}
      xTicks={[1, 2, 3, 4, 5, 6, 7, 8]}
      yTicks={[9.5, 10, 10.5]}
      xLabel="replicate"
      yLabel="value (a.u.)"
      description={`Eight synthetic readings with mean ${mean.toFixed(2)} and shaded band of one sample standard deviation, ${deviation.toFixed(2)}.`}
    >
      {(x, y) => (
        <>
          <rect
            className="stat-band"
            x={x(0)}
            width={x(8.5) - x(0)}
            y={y(mean + deviation)}
            height={y(mean - deviation) - y(mean + deviation)}
          />
          <path
            className="plot-curve stat-mean"
            d={`M${x(0)} ${y(mean)}H${x(8.5)}`}
          />
          {readings.map((v, i) => (
            <circle
              className="plot-point"
              key={i}
              cx={x(i + 1)}
              cy={y(v)}
              r="4"
            />
          ))}
          <text
            className="plot-type"
            textAnchor="end"
            x={x(8.5)}
            y={y(10.6) - 12}
          >
            mean ± SD
          </text>
        </>
      )}
    </Plot>
  );
}

export function ScientificFigure() {
  const frame = useRef<HTMLElement>(null);
  const [visible, setVisible] = useState(false);
  const [pageVisible, setPageVisible] = useState(!document.hidden);
  const [reduced, setReduced] = useState(
    () => matchMedia("(prefers-reduced-motion: reduce)").matches,
  );
  const [index, setIndex] = useState(0);
  const remaining = useRef(8000);
  const playing = visible && pageVisible && !reduced;
  useEffect(() => {
    const media = matchMedia("(prefers-reduced-motion: reduce)");
    const motion = () => setReduced(media.matches);
    const visibility = () => setPageVisible(!document.hidden);
    media.addEventListener("change", motion);
    document.addEventListener("visibilitychange", visibility);
    const observer = new IntersectionObserver(([entry]) =>
      setVisible(entry.isIntersecting),
    );
    if (frame.current) observer.observe(frame.current);
    return () => {
      media.removeEventListener("change", motion);
      document.removeEventListener("visibilitychange", visibility);
      observer.disconnect();
    };
  }, []);
  useEffect(() => {
    if (reduced) {
      remaining.current = 8000;
      setIndex(0);
    }
    if (!playing) return;
    const started = performance.now();
    let advanced = false;
    const timer = window.setTimeout(() => {
      advanced = true;
      remaining.current = 8000;
      setIndex((i) => (i + 1) % scenes.length);
    }, remaining.current);
    return () => {
      clearTimeout(timer);
      if (!advanced)
        remaining.current = Math.max(
          0,
          remaining.current - (performance.now() - started),
        );
    };
  }, [playing, reduced, index]);
  return (
    <figure
      ref={frame}
      className="scientific-figure"
      data-figure={index + 1}
      data-playing={playing}
    >
      <div className="figure-meta">
        <span>
          <i />
          Method illustrations
        </span>
        <span>Fig. 0{index + 1}</span>
      </div>
      <div className="figure-viewport">
        {[
          <ResponseSurface playing={playing && index === 0} />,
          <Quadrature />,
          <Decay />,
          <Measurements />,
        ].map((scene, i) => (
          <div
            key={i}
            className={"figure-layer" + (i === index ? " is-current" : "")}
            aria-hidden={i !== index}
          >
            {scene}
          </div>
        ))}
      </div>
      <figcaption>
        <span>{scenes[index][0]}</span>
        <code>{scenes[index][1]}</code>
      </figcaption>
    </figure>
  );
}

export function IntegrationPlot({ unitSpacing }: { unitSpacing: boolean }) {
  const heights = [0, 1, 3, 4];
  const positions = unitSpacing ? [0, 1, 2, 3] : heights;
  const x = (v: number) => 43 + v * 70;
  const y = (v: number) => 140 - v * 26;
  return (
    <svg
      className="integration-plot"
      data-spacing={unitSpacing ? "unit" : "actual"}
      viewBox="0 0 365 190"
      role="img"
      aria-label={
        unitSpacing
          ? "Sample heights zero, one, three, four placed a unit apart. The three trapezoids have total area six."
          : "Sample heights plotted at x equals zero, one, three, four. The three trapezoids have total area eight."
      }
    >
      {[0, 2, 4].map((v) => (
        <g key={v}>
          <line className="plot-grid" x1={x(0)} x2={x(4)} y1={y(v)} y2={y(v)} />
          <text
            className="plot-type"
            x={x(0) - 10}
            y={y(v) + 4}
            textAnchor="end"
          >
            {v}
          </text>
        </g>
      ))}
      <path className="plot-axis" d={`M${x(0)} ${y(4)}V${y(0)}H${x(4)}`} />
      <Trapezoids positions={positions} heights={heights} x={x} y={y} />
      {[0, 1, 2, 3, 4].map((v) => (
        <text
          key={v}
          className="plot-type"
          textAnchor="middle"
          x={x(v)}
          y={y(0) + 18}
        >
          {v}
        </text>
      ))}
      <text className="plot-type" x={x(0)} y="22">
        f(x)
      </text>
      <text className="plot-type" textAnchor="end" x={x(4)} y="180">
        {unitSpacing ? "assumed coordinate" : "sample coordinate x"}
      </text>
    </svg>
  );
}
