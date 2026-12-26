import Container from "@/components/ui/Container";
import HeroSlides from "@/components/sections/HeroSlides";
import Button from "@/components/ui/Button";
import { whatsappHref } from "@/lib/site-config";

export default function Hero({
  eyebrow,
  title,
  subtitle,
  imageBase,
  imageAlt,
  slides = [],
}: {
  /** Optional: skip it when it would only restate the headline. */
  eyebrow?: string;
  title: string;
  subtitle: string;
  /** Path without extension; expects `${imageBase}.webp` */
  imageBase: string;
  imageAlt: string;
  /** Extra photos that crossfade over the main one; each path is without
   * extension and expects `.webp`. Decorative, so they
   * carry no alt text. They load after the page has (see HeroSlides) and
   * don't show under reduced motion. */
  slides?: readonly string[];
}) {
  return (
    <div className="dark-section relative isolate overflow-hidden bg-primary-900">
      {/* Plain img instead of next/image, for high fetch priority on this
          LCP image. One full-size file for every screen: a phone crops the
          16:9 photo to its tall hero, so it needs as many pixels as a desktop. */}
      <div className="absolute inset-0 -z-10 opacity-30">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src={`${imageBase}.webp`}
          alt={imageAlt}
          width={2560}
          height={1440}
          fetchPriority="high"
          className="hero-zoom absolute inset-0 h-full w-full object-cover"
        />
        <HeroSlides slides={slides} />
      </div>
      <Container className="py-24 sm:py-32 lg:py-40">
        <div className="hero-rise max-w-3xl">
          {eyebrow && (
            <p className="mb-3 text-sm font-semibold tracking-wider text-accent-400 uppercase">
              {eyebrow}
            </p>
          )}
          <h1 className="text-4xl font-bold tracking-tight text-white sm:text-5xl lg:text-6xl">
            {title}
          </h1>
          <p className="mt-6 text-lg leading-relaxed text-slate-200">
            {subtitle}
          </p>
          <div className="mt-10 flex flex-wrap gap-4">
            <Button href={whatsappHref} external>
              Request a Consultation
            </Button>
            <Button href="/projects" variant="secondary">
              View Our Projects
            </Button>
          </div>
        </div>
      </Container>
    </div>
  );
}
