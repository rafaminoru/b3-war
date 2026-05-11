import { ReactNode } from "react";

export function H1({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <h1 className={`text-2xl font-bold text-gray-900 ${className}`}>{children}</h1>;
}

export function H2({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <h2 className={`text-xl font-semibold text-gray-800 ${className}`}>{children}</h2>;
}

export function H3({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <h3 className={`text-base font-semibold text-gray-700 ${className}`}>{children}</h3>;
}

export function Body({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <p className={`text-sm text-gray-600 leading-relaxed ${className}`}>{children}</p>;
}

export function Caption({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <span className={`text-xs text-gray-500 ${className}`}>{children}</span>;
}
