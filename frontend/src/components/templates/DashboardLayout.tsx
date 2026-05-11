import Link from "next/link";
import { ReactNode } from "react";
import { BarChart2, Crosshair, Home } from "lucide-react";
import { ShutdownButton } from "@/components/atoms/ShutdownButton";

interface DashboardLayoutProps {
  children: ReactNode;
}

const NAV = [
  { href: "/", label: "Dashboard", icon: Home },
  { href: "/war-impact", label: "Impacto Guerra", icon: Crosshair },
];

export function DashboardLayout({ children }: DashboardLayoutProps) {
  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center gap-6">
          <div className="flex items-center gap-2 font-bold text-indigo-700 text-lg">
            <BarChart2 className="w-5 h-5" />
            B3 War BI
          </div>
          <nav className="flex items-center gap-1">
            {NAV.map(({ href, label, icon: Icon }) => (
              <Link
                key={href}
                href={href}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm text-gray-600 hover:bg-gray-100 hover:text-gray-900 transition-colors"
              >
                <Icon className="w-4 h-4" />
                {label}
              </Link>
            ))}
          </nav>
          <div className="ml-auto flex items-center gap-3">
            <span className="text-xs text-gray-400 hidden md:block">
              B3 via Yahoo Finance · Israel × Irã 2025-26
            </span>
            <ShutdownButton />
          </div>
        </div>
      </header>
      <main className="max-w-7xl mx-auto px-4 py-6">{children}</main>
    </div>
  );
}
