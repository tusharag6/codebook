import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { cn } from "@/lib/utils";
import { FOCUS_RING_LINK } from "@/components/ui/styles";

type BackLinkProps = {
  href: string;
  children: React.ReactNode;
  className?: string;
};

/** Editorial monospace back-navigation link used at the top of subpages. */
export function BackLink({ href, children, className }: BackLinkProps) {
  return (
    <Link
      href={href}
      className={cn(
        "group inline-flex items-center gap-1.5 font-mono text-xs text-slate-500 dark:text-[color:var(--ax-muted)] hover:text-slate-950 dark:hover:text-[color:var(--ax-accent)] transition-colors",
        FOCUS_RING_LINK,
        className
      )}
    >
      <ArrowLeft
        className="w-3.5 h-3.5 transition-transform duration-200 group-hover:-translate-x-0.5"
        aria-hidden="true"
      />
      <span>{children}</span>
    </Link>
  );
}
