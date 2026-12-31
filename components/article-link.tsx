"use client";

import { Link2 } from "lucide-react";
import { useState } from "react";
import { FOCUS_RING_LINK } from "@/components/ui/styles";

export default function ArticleLink() {
  const [label, setLabel] = useState("Copy link");

  async function copyLink() {
    try {
      await navigator.clipboard.writeText(location.origin + location.pathname);
      setLabel("Copied");
    } catch {
      setLabel("Copy failed. Retry");
    }
  }

  return (
    <button type="button" onClick={copyLink} className={`inline-flex min-h-8 cursor-pointer items-center gap-1.5 hover:text-foreground ${FOCUS_RING_LINK}`}>
      <Link2 size={14} aria-hidden="true" />
      <span aria-live="polite">{label}</span>
    </button>
  );
}
