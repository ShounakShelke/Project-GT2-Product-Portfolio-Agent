import type { HTMLAttributes } from "react";
import cadillacLogoUrl from "@/assets/cadillac-logo-2021.svg";

export function MacCrestLogo({ className = "", ...props }: HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      role="img"
      aria-label="Project MAC26i Cadillac monochrome logo"
      className={`flex aspect-square items-center justify-center overflow-hidden rounded-full border border-white/22 bg-white shadow-[0_10px_32px_rgba(0,0,0,0.38)] ${className}`}
      {...props}
    >
      <img
        src={cadillacLogoUrl}
        alt=""
        className="h-[58%] w-[82%] object-contain grayscale contrast-200"
        draggable={false}
      />
    </div>
  );
}
