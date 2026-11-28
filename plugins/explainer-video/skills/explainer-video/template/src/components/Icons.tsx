import { C } from "../theme";

type P = { size?: number; color?: string; style?: React.CSSProperties };

const base = (size: number, style?: React.CSSProperties) => ({
  width: size,
  height: size,
  viewBox: "0 0 64 64",
  fill: "none",
  style,
});

export const Plane: React.FC<P> = ({ size = 96, color = C.accent, style }) => (
  <svg {...base(size, style)}>
    <path
      d="M58 22c1.7-1.7 1.7-4.3 0-6s-4.3-1.7-6 0L42 26 18 18l-6 6 18 12-8 9h-8l-4 4 11 4 4 11 4-4v-8l9-8 12 18 6-6-8-24 10-10z"
      fill={color}
    />
  </svg>
);

export const Passport: React.FC<P> = ({ size = 200, color = C.accent, style }) => (
  <svg width={size} height={size * 1.35} viewBox="0 0 100 135" style={style}>
    <rect x="2" y="2" width="96" height="131" rx="8" fill={color} />
    <rect x="10" y="10" width="80" height="115" rx="4" fill="none" stroke="#d9b98a" strokeWidth="1.5" opacity="0.7" />
    <circle cx="50" cy="58" r="20" fill="none" stroke="#d9b98a" strokeWidth="2.5" />
    <circle cx="50" cy="58" r="9" fill="#d9b98a" opacity="0.85" />
    <text x="50" y="104" textAnchor="middle" fill="#d9b98a" fontSize="11" fontFamily="serif" letterSpacing="2">
      PASSPORT
    </text>
  </svg>
);

export const Mail: React.FC<P> = ({ size = 96, color = C.ink, style }) => (
  <svg {...base(size, style)}>
    <rect x="6" y="14" width="52" height="36" rx="5" stroke={color} strokeWidth="4" />
    <path d="M8 18l24 18 24-18" stroke={color} strokeWidth="4" strokeLinejoin="round" />
  </svg>
);

export const Folder: React.FC<P> = ({ size = 240, color = C.inkSoft, style }) => (
  <svg {...base(size, style)}>
    <path d="M4 16a4 4 0 014-4h16l6 6h26a4 4 0 014 4v28a4 4 0 01-4 4H8a4 4 0 01-4-4V16z" fill={C.paper} stroke={color} strokeWidth="3" />
    <path d="M4 26h56" stroke={color} strokeWidth="3" />
  </svg>
);

export const House: React.FC<P> = ({ size = 96, color = C.accent, style }) => (
  <svg {...base(size, style)}>
    <path d="M8 30L32 10l24 20" stroke={color} strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" />
    <path d="M14 26v28h36V26" stroke={color} strokeWidth="5" strokeLinejoin="round" />
    <rect x="27" y="38" width="10" height="16" fill={color} />
  </svg>
);

export const Car: React.FC<P> = ({ size = 96, color = C.ink, style }) => (
  <svg {...base(size, style)}>
    <path d="M10 38l6-14a4 4 0 013.7-2.5h24.6A4 4 0 0148 24l6 14" stroke={color} strokeWidth="4" strokeLinejoin="round" />
    <rect x="6" y="36" width="52" height="14" rx="4" fill={color} />
    <circle cx="18" cy="52" r="5" fill={C.paper} stroke={color} strokeWidth="3" />
    <circle cx="46" cy="52" r="5" fill={C.paper} stroke={color} strokeWidth="3" />
  </svg>
);

export const Warning: React.FC<P> = ({ size = 120, color = C.warn, style }) => (
  <svg {...base(size, style)}>
    <path d="M32 6L60 56H4L32 6z" fill={C.warnBg} stroke={color} strokeWidth="4" strokeLinejoin="round" />
    <path d="M32 24v16" stroke={color} strokeWidth="5" strokeLinecap="round" />
    <circle cx="32" cy="48" r="3" fill={color} />
  </svg>
);

export const Check: React.FC<P & { p?: number }> = ({ size = 64, color = C.okText, style, p = 1 }) => (
  <svg {...base(size, style)}>
    <circle cx="32" cy="32" r="28" fill={color} />
    <path d="M19 33l9 9 17-19" stroke="#fff" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" pathLength={1}
      strokeDasharray={1} strokeDashoffset={1 - p} />
  </svg>
);

export const Cross: React.FC<P> = ({ size = 64, color = C.ngText, style }) => (
  <svg {...base(size, style)}>
    <circle cx="32" cy="32" r="28" fill={color} />
    <path d="M22 22l20 20M42 22L22 42" stroke="#fff" strokeWidth="6" strokeLinecap="round" />
  </svg>
);

export const Hourglass: React.FC<P> = ({ size = 64, color = C.waitText, style }) => (
  <svg {...base(size, style)}>
    <circle cx="32" cy="32" r="28" fill={color} />
    <path d="M23 18h18M23 46h18M25 18c0 8 14 10 14 14s-14 6-14 14M39 18c0 8-14 10-14 14s14 6 14 14" stroke="#fff" strokeWidth="3.5" strokeLinecap="round" />
  </svg>
);

export const Magnifier: React.FC<P> = ({ size = 120, color = C.accent, style }) => (
  <svg {...base(size, style)}>
    <circle cx="27" cy="27" r="17" fill={C.paper} stroke={color} strokeWidth="5" />
    <path d="M40 40l16 16" stroke={color} strokeWidth="7" strokeLinecap="round" />
  </svg>
);

export const Cursor: React.FC<P> = ({ size = 72, style }) => (
  <svg {...base(size, style)}>
    <path d="M14 6l34 26-15 3 9 18-7 3-9-18-12 10V6z" fill="#fff" stroke={C.ink} strokeWidth="3.5" strokeLinejoin="round" />
  </svg>
);

export const Chat: React.FC<P> = ({ size = 72, color = C.accent, style }) => (
  <svg {...base(size, style)}>
    <path d="M8 12h48v32H28l-12 10V44H8V12z" fill={color} />
    <circle cx="22" cy="28" r="3.5" fill="#fff" />
    <circle cx="32" cy="28" r="3.5" fill="#fff" />
    <circle cx="42" cy="28" r="3.5" fill="#fff" />
  </svg>
);
