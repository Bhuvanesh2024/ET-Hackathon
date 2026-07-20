'use client';

/**
 * NetworkGraphBackground
 * ======================
 * Purely decorative animated SVG background inspired by cyber-threat
 * network visualisation. Renders floating nodes (red + cyan) connected
 * by animated edge lines. Sits behind the main content with
 * `pointer-events: none` and very low opacity so it adds depth without
 * hurting readability.
 *
 * Respects `prefers-reduced-motion` via the global CSS rule that
 * collapses all animation durations to near-zero.
 */

export function NetworkGraphBackground() {
  // Static node positions (percentage-based so they scale with viewport)
  const nodes = [
    { cx: 8, cy: 15, r: 3, color: '#ef4444', delay: 0 },
    { cx: 22, cy: 35, r: 2.5, color: '#22d3ee', delay: 1.2 },
    { cx: 15, cy: 70, r: 2, color: '#ef4444', delay: 2.4 },
    { cx: 40, cy: 20, r: 3.5, color: '#22d3ee', delay: 0.8 },
    { cx: 55, cy: 55, r: 2, color: '#ef4444', delay: 3.0 },
    { cx: 70, cy: 15, r: 2.5, color: '#22d3ee', delay: 1.6 },
    { cx: 85, cy: 40, r: 3, color: '#ef4444', delay: 0.4 },
    { cx: 75, cy: 75, r: 2, color: '#22d3ee', delay: 2.0 },
    { cx: 92, cy: 65, r: 2.5, color: '#ef4444', delay: 3.5 },
    { cx: 50, cy: 85, r: 3, color: '#22d3ee', delay: 1.0 },
    { cx: 30, cy: 90, r: 2, color: '#ef4444', delay: 2.8 },
    { cx: 65, cy: 92, r: 2.5, color: '#22d3ee', delay: 0.6 },
  ];

  // Edges connect pairs of node indices
  const edges = [
    [0, 1], [1, 2], [1, 3], [3, 4], [3, 5],
    [5, 6], [6, 7], [4, 7], [7, 8], [4, 9],
    [2, 10], [9, 10], [9, 11], [7, 11], [0, 3],
    [5, 8], [2, 4], [6, 8],
  ];

  return (
    <div
      className="fixed inset-0 z-0 overflow-hidden pointer-events-none"
      aria-hidden="true"
    >
      {/* Large ambient glowing blobs matching the first reference image */}
      <div 
        className="absolute top-[-20%] right-[-10%] w-[80vw] h-[80vw] rounded-full filter blur-[140px] opacity-[0.06] dark:opacity-[0.14] pointer-events-none animate-pulse-slow"
        style={{
          background: 'radial-gradient(circle, rgba(239, 68, 68, 0.35) 0%, rgba(249, 115, 22, 0.18) 50%, transparent 100%)',
          animationDuration: '10s',
        }}
      />
      <div 
        className="absolute bottom-[-15%] left-[-10%] w-[60vw] h-[60vw] rounded-full filter blur-[120px] opacity-[0.04] dark:opacity-[0.09] pointer-events-none animate-pulse-slow"
        style={{
          background: 'radial-gradient(circle, rgba(34, 211, 238, 0.28) 0%, rgba(59, 130, 246, 0.12) 50%, transparent 100%)',
          animationDuration: '14s',
        }}
      />
      <svg
        className="w-full h-full opacity-[0.22] relative z-10"
        viewBox="0 0 100 100"
        preserveAspectRatio="xMidYMid slice"
        xmlns="http://www.w3.org/2000/svg"
      >
        <defs>
          {/* Glow filters for nodes */}
          <filter id="node-glow-red" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur in="SourceGraphic" stdDeviation="1.0" />
          </filter>
          <filter id="node-glow-cyan" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur in="SourceGraphic" stdDeviation="0.8" />
          </filter>
        </defs>

        {/* Animated edges */}
        {edges.map(([from, to], i) => (
          <line
            key={`edge-${i}`}
            x1={nodes[from].cx}
            y1={nodes[from].cy}
            x2={nodes[to].cx}
            y2={nodes[to].cy}
            stroke={i % 2 === 0 ? '#ef4444' : '#22d3ee'}
            strokeWidth={0.28}
            strokeOpacity={0.7}
            className="animate-edge-flow"
            style={{ animationDelay: `${i * 0.3}s` }}
          />
        ))}

        {/* Nodes with glow + float */}
        {nodes.map((node, i) => (
          <g
            key={`node-${i}`}
            className="animate-node-float"
            style={{ animationDelay: `${node.delay}s` }}
          >
            {/* Glow halo */}
            <circle
              cx={node.cx}
              cy={node.cy}
              r={node.r * 2.8}
              fill={node.color}
              opacity={0.45}
              filter={node.color === '#ef4444' ? 'url(#node-glow-red)' : 'url(#node-glow-cyan)'}
              className="animate-glow-pulse"
              style={{ animationDelay: `${node.delay + 0.5}s` }}
            />
            {/* Core dot */}
            <circle
              cx={node.cx}
              cy={node.cy}
              r={node.r}
              fill={node.color}
              opacity={1.0}
            />
            {/* Bright center */}
            <circle
              cx={node.cx}
              cy={node.cy}
              r={node.r * 0.4}
              fill="#ffffff"
              opacity={0.8}
            />
          </g>
        ))}
      </svg>
    </div>
  );
}
