import type { Config } from "tailwindcss";

/**
 * AutoRPA — Linear-inspired Tailwind config.
 *
 * Tokens live in `app/globals.css` as CSS variables.
 * Reference: `design-system/DESIGN.md`.
 */
const config: Config = {
  darkMode: "class",
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
    "./src/app/**/*.{ts,tsx}",
    "./src/components/**/*.{ts,tsx}",
    "./src/features/**/*.{ts,tsx}",
    "./src/lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Linear semantic tokens (read CSS vars)
        brand: {
          DEFAULT: "var(--brand)",
          hover: "var(--brand-hover)",
          pressed: "var(--brand-pressed)",
          soft: "var(--brand-soft)",
          glow: "var(--brand-glow)",
        },
        canvas: "var(--canvas)",
        surface: "var(--surface)",
        elevated: "var(--elevated)",
        "input-bg": "var(--input-bg)",
        overlay: "var(--overlay)",
        "border-subtle": "var(--border-subtle)",
        "border-default": "var(--border-default)",
        "border-strong": "var(--border-strong)",
        "text-primary": "var(--text-primary)",
        "text-secondary": "var(--text-secondary)",
        "text-tertiary": "var(--text-tertiary)",
        "text-disabled": "var(--text-disabled)",
        success: {
          DEFAULT: "var(--success)",
          soft: "var(--success-soft)",
        },
        warning: {
          DEFAULT: "var(--warning)",
          soft: "var(--warning-soft)",
        },
        danger: {
          DEFAULT: "var(--danger)",
          soft: "var(--danger-soft)",
        },
        info: {
          DEFAULT: "var(--info)",
          soft: "var(--info-soft)",
        },

        // ---- shadcn legacy mapping (so existing components still work) ----
        background: "var(--canvas)",
        foreground: "var(--text-primary)",
        card: {
          DEFAULT: "var(--surface)",
          foreground: "var(--text-primary)",
        },
        popover: {
          DEFAULT: "var(--elevated)",
          foreground: "var(--text-primary)",
        },
        muted: {
          DEFAULT: "var(--elevated)",
          foreground: "var(--text-tertiary)",
        },
        primary: {
          DEFAULT: "var(--brand)",
          foreground: "#FFFFFF",
        },
        secondary: {
          DEFAULT: "var(--elevated)",
          foreground: "var(--text-primary)",
        },
        accent: {
          DEFAULT: "var(--brand-soft)",
          foreground: "var(--brand)",
        },
        destructive: {
          DEFAULT: "var(--danger)",
          foreground: "#FFFFFF",
        },
        border: "var(--border-subtle)",
        input: "var(--border-default)",
        ring: "var(--brand)",
        sidebar: {
          DEFAULT: "var(--surface)",
          foreground: "var(--text-secondary)",
          primary: "var(--brand)",
          "primary-foreground": "#FFFFFF",
          accent: "var(--brand-soft)",
          "accent-foreground": "var(--brand)",
          border: "var(--border-subtle)",
          ring: "var(--brand)",
        },
      },
      fontFamily: {
        sans: [
          "Inter Variable",
          "Inter",
          "-apple-system",
          "BlinkMacSystemFont",
          "Segoe UI",
          "sans-serif",
        ],
        mono: [
          "Berkeley Mono",
          "JetBrains Mono",
          "ui-monospace",
          "SF Mono",
          "Menlo",
          "monospace",
        ],
      },
      borderRadius: {
        sm: "4px",
        DEFAULT: "6px",
        md: "6px",
        lg: "8px",
        xl: "12px",
        "2xl": "16px",
      },
      boxShadow: {
        pop: "0 8px 24px -8px rgba(0,0,0,0.6), 0 0 0 1px rgba(255,255,255,0.04)",
        modal:
          "0 24px 48px -12px rgba(0,0,0,0.6), 0 0 0 1px rgba(255,255,255,0.04)",
        focus: "0 0 0 3px var(--brand-glow)",
      },
      transitionDuration: {
        fast: "120ms",
        DEFAULT: "150ms",
        slow: "180ms",
      },
      transitionTimingFunction: {
        DEFAULT: "cubic-bezier(0.4, 0, 0.2, 1)",
      },
      screens: {
        xs: "480px",
        sm: "640px",
        md: "768px",
        lg: "1024px",
        xl: "1280px",
        "2xl": "1536px",
      },
      keyframes: {
        fadeUp: {
          "0%": { opacity: "0", transform: "translateY(4px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        popIn: {
          "0%": { opacity: "0", transform: "scale(0.96)" },
          "100%": { opacity: "1", transform: "scale(1)" },
        },
      },
      animation: {
        "fade-up": "fadeUp 140ms cubic-bezier(0.4, 0, 0.2, 1)",
        "pop-in": "popIn 160ms cubic-bezier(0.4, 0, 0.2, 1)",
      },
    },
  },
  plugins: [],
};

export default config;
