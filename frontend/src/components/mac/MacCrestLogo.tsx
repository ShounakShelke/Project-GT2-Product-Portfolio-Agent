import type { SVGProps } from "react";

export function MacCrestLogo(props: SVGProps<SVGSVGElement>) {
  return (
    <svg
      viewBox="0 0 180 120"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      role="img"
      aria-label="MAC grille logo"
      {...props}
    >
      <text
        x="90"
        y="43"
        textAnchor="middle"
        fill="white"
        fontFamily="Open Sans, Arial, sans-serif"
        fontSize="48"
        fontWeight="800"
      >
        MAC
      </text>

      <path
        d="M13 58H167L153 94L90 109L27 94L13 58Z"
        fill="#05080b"
        stroke="white"
        strokeWidth="5"
        strokeLinejoin="round"
      />
      <path d="M24 67H156" stroke="white" strokeWidth="4" />
      <path d="M28 78H152" stroke="white" strokeWidth="4" />
      <path d="M35 90H145" stroke="white" strokeWidth="4" />

      <path d="M49 59V99" stroke="white" strokeWidth="4" />
      <path d="M90 59V108" stroke="white" strokeWidth="4" />
      <path d="M131 59V99" stroke="white" strokeWidth="4" />

      <path d="M22 58L35 94" stroke="white" strokeWidth="4" />
      <path d="M158 58L145 94" stroke="white" strokeWidth="4" />

      <rect x="78" y="62" width="24" height="16" fill="white" />
      <rect x="31" y="62" width="39" height="12" fill="white" />
      <rect x="110" y="62" width="39" height="12" fill="white" />
      <rect x="35" y="82" width="37" height="13" fill="white" />
      <rect x="108" y="82" width="37" height="13" fill="white" />

      <path d="M18 58H162" stroke="#05080b" strokeWidth="2" />
      <path d="M27 96L90 111L153 96" stroke="#05080b" strokeOpacity="0.5" strokeWidth="2" />
    </svg>
  );
}
