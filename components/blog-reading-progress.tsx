"use client";

import { motion, useScroll } from "motion/react";
import { useEffect, useRef, useState, type ReactNode } from "react";

export default function BlogReadingProgress({
  children,
  className,
}: {
  children: ReactNode;
  className: string;
}) {
  const article = useRef<HTMLElement>(null);
  const [showProgress, setShowProgress] = useState(false);
  const { scrollYProgress } = useScroll({
    target: article,
    offset: ["start start", "end end"],
  });

  useEffect(() => {
    const element = article.current;
    if (!element) return;
    const measure = () => setShowProgress(element.offsetHeight > window.innerHeight);
    const observer = new ResizeObserver(measure);
    observer.observe(element);
    window.addEventListener("resize", measure);
    measure();
    return () => {
      observer.disconnect();
      window.removeEventListener("resize", measure);
    };
  }, []);

  return (
    <>
      {showProgress && (
        <motion.div aria-hidden="true" style={{ scaleX: scrollYProgress }}
          className="pointer-events-none fixed inset-x-0 top-0 z-40 h-0.5 origin-left bg-primary motion-reduce:transition-none" />
      )}
      <article ref={article} id="blog-article" className={className}>{children}</article>
    </>
  );
}
