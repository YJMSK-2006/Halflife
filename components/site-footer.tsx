import Link from "next/link";

export function SiteFooter() {
  return (
    <footer className="border-t border-line">
      <p className="mx-auto max-w-3xl px-4 py-5 text-xs leading-relaxed muted sm:px-6">
        Built by Yemineni Jyothi Madhava Saikrishna{" "}
        <a className="underline" href="https://github.com/YJMSK-2006/Halflife">
          Source
        </a>
        .{" "}
        <Link className="underline" href="/about#credits">
          Credits and licences
        </Link>
        . Non‑commercial.
      </p>
    </footer>
  );
}
