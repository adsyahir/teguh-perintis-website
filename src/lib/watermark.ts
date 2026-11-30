/**
 * Every protected photo has a sibling `<name>.wm.webp` with "TEGUH PERINTIS"
 * repeated across it (scripts/watermark.py). ProtectedImage lays it over the
 * shown photo, invisible, so saving or opening the image gives that copy.
 */
export function wmSrc(src: string) {
  return src.replace(/\.webp$/, ".wm.webp");
}
