"use client";
import React, { useEffect, useRef } from "react";
import { FOCUS_RING_CARD } from "@/components/ui/styles";

export default function BlogArticleBody({
  html,
}: {
  html: string;
}) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const root = containerRef.current;
    if (!root) return;

    const cleanups: (() => void)[] = [];
    const pres = Array.from(root.querySelectorAll("pre"));

    for (const pre of pres) {
      const wrapper = pre.closest(".code-block");
      if (!wrapper) continue;

      pre.tabIndex = 0;
      const codeEl = pre.querySelector("code");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `code-copy ${FOCUS_RING_CARD}`;
      const label = document.createElement("span");
      label.className = "sr-only";
      label.setAttribute("aria-live", "polite");
      btn.appendChild(label);

      function setLabel(message: string) {
        label.textContent = message;
        btn.title = message;
        btn.dataset.state = message === "Copied" ? "success" : message === "Copy failed" ? "error" : "idle";
      }
      setLabel("Copy code");

      let timer: ReturnType<typeof setTimeout> | undefined;
      const onClick = async () => {
        const text = codeEl?.textContent ?? "";
        if (timer) clearTimeout(timer);
        try {
          if (!navigator?.clipboard?.writeText) {
            throw new Error("Clipboard API unavailable");
          }
          await navigator.clipboard.writeText(text);
          setLabel("Copied");
          timer = setTimeout(() => {
            setLabel("Copy code");
          }, 1800);
        } catch {
          setLabel("Copy failed");
          timer = setTimeout(() => {
            setLabel("Copy code");
          }, 2400);
        }
      };

      btn.addEventListener("click", onClick);
      wrapper.appendChild(btn);

      cleanups.push(() => {
        btn.removeEventListener("click", onClick);
        if (timer) clearTimeout(timer);
        btn.remove();
      });
    }

    return () => {
      for (const cleanup of cleanups) {
        cleanup();
      }
    };
  }, [html]);

  return (
    <div
      ref={containerRef}
      className="prose-blog mt-8 pb-8"
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
}
