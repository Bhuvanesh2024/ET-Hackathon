import type { Config } from 'tailwindcss';

/*
 * The `surface.*` and `fg.*` palettes below resolve at runtime via CSS
 * variables defined in `src/app/globals.css`. That layer is what powers
 * the WS-F1 light theme: when `<html data-theme="light">` is set, the
 * variables flip and any `bg-surface-card`, `text-fg-primary`, etc. class
 * automatically follows — no per-component branching required.
 *
 * `brand.*`, `severity.*`, and `status.*` are deliberately theme-agnostic
 * (a "high"-severity alert should look the same in both themes).
 *
 * Migration playbook for un-themed surfaces lives in
 * `apps/docs/docs/operations/theming.md`.
 */
const config: Config = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
    '../../packages/ui/src/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        // Primary brand — red/orange accent for SeCuR’s cybersecurity identity.
        // Deep ember → vivid orange ramp for CTAs, links, and active state.
        brand: {
          50: 'var(--brand-50)',
          100: 'var(--brand-100)',
          200: 'var(--brand-200)',
          300: 'var(--brand-300)',
          400: 'var(--brand-400)',
          500: 'var(--brand-500)',
          600: 'var(--brand-600)',
          700: 'var(--brand-700)',
          800: 'var(--brand-800)',
          900: 'var(--brand-900)',
        },
        blue: {
          50: 'var(--blue-50)',
          100: 'var(--blue-100)',
          200: 'var(--blue-200)',
          300: 'var(--blue-300)',
          400: 'var(--blue-400)',
          500: 'var(--blue-500)',
          600: 'var(--blue-600)',
          700: 'var(--blue-700)',
          800: 'var(--blue-800)',
          900: 'var(--blue-900)',
        },
        indigo: {
          50: 'var(--indigo-50)',
          100: 'var(--indigo-100)',
          200: 'var(--indigo-200)',
          300: 'var(--indigo-300)',
          400: 'var(--indigo-400)',
          500: 'var(--indigo-500)',
          600: 'var(--indigo-600)',
          700: 'var(--indigo-700)',
          800: 'var(--indigo-800)',
          900: 'var(--indigo-900)',
        },
        sky: {
          50: 'var(--sky-50)',
          100: 'var(--sky-100)',
          200: 'var(--sky-200)',
          300: 'var(--sky-300)',
          400: 'var(--sky-400)',
          500: 'var(--sky-500)',
          600: 'var(--sky-600)',
          700: 'var(--sky-700)',
          800: 'var(--sky-800)',
          900: 'var(--sky-900)',
        },
        // Surface ramp — themeable. Resolves to dark hex values on
        // `[data-theme="dark"]` and slate-tinted whites on
        // `[data-theme="light"]`.
        surface: {
          base: 'var(--surface-base)',
          raised: 'var(--surface-raised)',
          card: 'var(--surface-card)',
          hover: 'var(--surface-hover)',
          subtle: 'var(--surface-subtle)',
          border: 'var(--surface-border)',
          divider: 'var(--surface-divider)',
        },
        // Foreground ramp — themeable. `fg-primary` is the highest-contrast
        // token, `fg-subtle` is the lowest. Use these instead of raw
        // `text-white` / `text-gray-*` on chrome so the text inverts in
        // light mode.
        fg: {
          primary: 'var(--fg-primary)',
          secondary: 'var(--fg-secondary)',
          muted: 'var(--fg-muted)',
          subtle: 'var(--fg-subtle)',
          inverse: 'var(--fg-inverse)',
        },
        // Severity scale shared by alerts, cases, dashboard, and detection rules.
        // Wired to the same hex values used in `getAlertSeverityColor()` so a
        // background-class swap stays consistent with text/badge colors.
        severity: {
          critical: '#ef4444',
          high: '#f97316',
          medium: '#eab308',
          low: '#3b82f6',
          info: '#22c55e',
        },
        // Connection / health status — used by LiveFeedPanel, connector cards, etc.
        status: {
          live: '#22c55e',
          warn: '#f59e0b',
          dead: '#ef4444',
          idle: '#64748b',
        },
        // Marketing-landing accents (T6.5). Strictly additive — these live in
        // a `landing.*` namespace so they cannot collide with the console
        // palette and only appear on `apps/web/src/components/landing/`
        // surfaces. Mirrors `docs/design/landing-page-design-tokens.md` §2.3.
        landing: {
          accent: {
            ember: '#ff6b35',
            crimson: '#ef4444',
          },
        },
        // VelvetEdge jewel-tone palette (T7.1). Strictly additive — these
        // live in a `velvet.*` namespace so they cannot collide with the
        // console palette and only appear on `apps/web/src/components/landing/`
        // surfaces and the magicui primitives those landing sections consume.
        // The console keeps its `surface.*` / `fg.*` / `brand.*` chrome.
        //
        // Body text is rendered against `surface-base` (#0F0F14). Per the
        // VelvetEdge spec rule 10 (WCAG AA ≥4.5:1) we ship lighter accents
        // for any colored TEXT context: mint #34D399 instead of emerald
        // #064E3B (10.67:1 vs 2.11:1), #FB7185 instead of ruby #9F1239
        // (7.07:1 vs 1.91:1), and #60A5FA instead of sapphire #1E3A8A
        // (7.65:1 vs 2.18:1). The dark base shades stay available for
        // gradient stops, fills, and borders where they look gem-like.
        velvet: {
          emerald: 'var(--velvet-emerald)',
          'emerald-light': 'var(--velvet-emerald-light)',
          'emerald-mint': 'var(--velvet-emerald-mint)',
          ruby: 'var(--velvet-ruby)',
          'ruby-light': 'var(--velvet-ruby-light)',
          'ruby-soft': 'var(--velvet-ruby-soft)',
          sapphire: 'var(--velvet-sapphire)',
          'sapphire-soft': 'var(--velvet-sapphire-soft)',
          'sapphire-softer': 'var(--velvet-sapphire-softer)',
          'surface-base': 'var(--velvet-surface-base)',
          'surface-raised': 'var(--velvet-surface-raised)',
          'surface-sunken': 'var(--velvet-surface-sunken)',
          'surface-overlay': 'var(--velvet-surface-overlay)',
          'content-primary': 'var(--velvet-content-primary)',
          'content-secondary': 'var(--velvet-content-secondary)',
          'content-tertiary': 'var(--velvet-content-tertiary)',
          border: 'var(--velvet-border)',
          'border-strong': 'var(--velvet-border-strong)',
          success: 'var(--velvet-success)',
          warning: 'var(--velvet-warning)',
          error: 'var(--velvet-error)',
          info: 'var(--velvet-info)',
        },
      },
      backgroundImage: {
        // Three brand-tinted gradients used by the landing page only. Resolve
        // to CSS variables defined in `globals.css` so a future light-mode
        // landing variant can flip the stops without touching components.
        'landing-grad-hero': 'var(--landing-grad-hero)',
        'landing-grad-pillars': 'var(--landing-grad-pillars)',
        'landing-grad-cta': 'var(--landing-grad-cta)',
        // VelvetEdge gradients (135deg per spec components rule 3).
        'velvet-emerald-cta': 'linear-gradient(135deg, #064E3B 0%, #065F46 100%)',
        'velvet-ruby-cta': 'linear-gradient(135deg, #9F1239 0%, #BE123C 100%)',
        'velvet-sapphire-soft': 'linear-gradient(135deg, #1E3A8A 0%, #1E40AF 100%)',
        'velvet-hero-grad':
          'radial-gradient(ellipse at top, rgba(6,78,59,0.35) 0%, rgba(15,15,20,0) 60%), linear-gradient(180deg, #0F0F14 0%, #0A0A0E 100%)',
        'velvet-pillars-grad':
          'linear-gradient(135deg, rgba(6,78,59,0.18) 0%, rgba(30,58,138,0.18) 100%)',
        'velvet-cta-grad':
          'radial-gradient(ellipse at center, rgba(159,18,57,0.28) 0%, rgba(15,15,20,0) 70%), linear-gradient(135deg, #0A0A0E 0%, #0F0F14 100%)',
      },
      boxShadow: {
        // VelvetEdge jewel-tone glows (spec §Elevation). One glow color per
        // element per spec rule 2; pair these with `motion-safe:` (or wrap in
        // a `prefers-reduced-motion` media query) so the glow does not render
        // when the user opted out — see globals.css `.velvet-glow-*` helpers.
        'glow-emerald-sm': '0 0 8px rgba(6, 78, 59, 0.30)',
        'glow-emerald-md': '0 0 20px rgba(6, 78, 59, 0.40)',
        'glow-emerald-lg': '0 0 36px rgba(52, 211, 153, 0.25)',
        'glow-ruby-sm': '0 0 8px rgba(159, 18, 57, 0.30)',
        'glow-ruby-md': '0 0 20px rgba(159, 18, 57, 0.40)',
        'glow-sapphire-sm': '0 0 8px rgba(30, 58, 138, 0.30)',
        'glow-sapphire-md': '0 0 20px rgba(30, 58, 138, 0.40)',
        // SeCuR brand glows (red/orange)
        'glow-brand-sm': '0 0 8px rgba(249, 115, 22, 0.25)',
        'glow-brand-md': '0 0 20px rgba(249, 115, 22, 0.35)',
        'glow-brand-lg': '0 0 36px rgba(249, 115, 22, 0.20)',
        'glow-red-sm': '0 0 8px rgba(239, 68, 68, 0.30)',
        'glow-red-md': '0 0 16px rgba(239, 68, 68, 0.40)',
        'glow-cyan-sm': '0 0 8px rgba(34, 211, 238, 0.30)',
        'glow-cyan-md': '0 0 16px rgba(34, 211, 238, 0.35)',
      },
      transitionTimingFunction: {
        // Easing tokens from `docs/design/landing-page-design-tokens.md` §7.1.
        'landing-out-expo': 'cubic-bezier(0.16, 1, 0.3, 1)',
        'landing-out-quart': 'cubic-bezier(0.25, 1, 0.5, 1)',
        'landing-in-out-quad': 'cubic-bezier(0.45, 0, 0.55, 1)',
      },
      fontFamily: {
        sans: ['var(--font-inter)', 'system-ui', 'sans-serif'],
        mono: ['var(--font-mono)', 'ui-monospace', 'monospace'],
        // VelvetEdge marketing typography — opt-in only. Console chrome keeps
        // Inter / JetBrains Mono. Loaded via `next/font/google` from the
        // landing `page.tsx` and `(marketing)/layout.tsx` so console pages
        // don't pay the network cost.
        'velvet-display': [
          'var(--font-velvet-display)',
          'ui-serif',
          'Georgia',
          'serif',
        ],
        'velvet-body': [
          'var(--font-velvet-body)',
          'system-ui',
          '-apple-system',
          'sans-serif',
        ],
        'velvet-mono': [
          'var(--font-velvet-mono)',
          'ui-monospace',
          'SFMono-Regular',
          'monospace',
        ],
      },
    },
  },
  plugins: [],
};

export default config;
