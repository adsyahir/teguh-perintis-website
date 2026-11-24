"use client";

import { useEffect, useState } from "react";

/**
 * The hero's extra slideshow photos. They mount only after the page has
 * finished loading (and the browser is idle), so they never compete with the
 * main hero photo or the rest of the page. Visitors who ask for reduced
 * motion never download them. The crossfade itself is CSS (globals.css).
 */
export default function HeroSlides({ slides }: { slides: readonly string[] }) {
  const [ready, setReady] = useState(false);

  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let idle = 0;
    const start = () => {
      idle = window.requestIdleCallback
        ? window.requestIdleCallback(() => setReady(true), { timeout: 2000 })
        : window.setTimeout(() => setReady(true), 200);
    };
    if (document.readyState === "complete") start();
    else window.addEventListener("load", start, { once: true });
    return () => {
      window.removeEventListener("load", start);
      if (window.cancelIdleCallback) window.cancelIdleCallback(idle);
      window.clearTimeout(idle);
    };
  }, []);

  if (!ready) return null;
  return slides.map((base, i) => (
    // eslint-disable-next-line @next/next/no-img-element
    <img
      key={base}
      src={`${base}-1440.webp`}
      srcSet={`${base}-768.webp 768w, ${base}-1440.webp 1440w`}
      sizes="100vw"
      alt=""
      aria-hidden="true"
      width={1440}
      height={810}
      decoding="async"
      className={`hero-slide hero-slide-${i + 1} hero-zoom absolute inset-0 h-full w-full object-cover`}
    />
  ));
}
