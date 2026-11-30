"use client";

import Image from "next/image";
import { useState } from "react";
import { wmSrc } from "@/lib/watermark";

/** A transparent 1x1 GIF: the copy's src until the visitor reaches for it. */
const BLANK = "data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==";

type Props = {
  src: string;
  alt: string;
  /** Applied to both layers, so sizing, object-fit and hover zoom match. */
  className?: string;
  /** Classes for the wrapper (not used with `fill`). */
  wrapperClassName?: string;
  loading?: "eager" | "lazy";
  fetchPriority?: "high" | "low" | "auto";
} & ({ fill: true; width?: never; height?: never } | { fill?: false; width: number; height: number });

/**
 * Shows a photo (which carries a small corner mark) with its fully
 * watermarked copy laid over it at opacity 0. The copy is what the visitor
 * actually right-clicks, long-presses or drags, so "Save image as" and "Open
 * image in new tab" give the fully watermarked file.
 *
 * The copy only downloads once the pointer or a finger reaches the photo
 * (hover, touch, press, right-click), so ordinary browsing loads each photo
 * once. The shown layer ignores the pointer and is hidden from screen
 * readers; the copy carries the alt.
 */
export default function ProtectedImage({
  src,
  alt,
  className = "",
  wrapperClassName = "",
  loading,
  fetchPriority,
  ...size
}: Props) {
  const [armed, setArmed] = useState(false);
  const arm = () => setArmed(true);

  const shown = (
    <Image
      src={src}
      alt=""
      aria-hidden="true"
      draggable={false}
      loading={loading}
      fetchPriority={fetchPriority}
      className={`pointer-events-none select-none ${className}`}
      {...size}
    />
  );
  const copy = (
    // A plain img: next/image can't swap in its src on demand.
    // eslint-disable-next-line @next/next/no-img-element
    <img
      src={armed ? wmSrc(src) : BLANK}
      alt={alt}
      width={size.fill ? undefined : size.width}
      height={size.fill ? undefined : size.height}
      decoding="async"
      onPointerEnter={arm}
      onPointerDown={arm}
      onTouchStart={arm}
      onContextMenu={arm}
      onFocus={arm}
      className={`${className} absolute! inset-0 h-full! w-full! opacity-0`}
    />
  );

  // `fill` images position themselves against the caller's positioned box.
  if (size.fill) {
    return (
      <>
        {shown}
        {copy}
      </>
    );
  }
  return (
    <span className={`relative block ${wrapperClassName}`}>
      {shown}
      {copy}
    </span>
  );
}
