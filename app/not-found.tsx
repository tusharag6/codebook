import { BackLink } from "@/components/ui/back-link";

export default function NotFound() {
  return (
    <main id="main-content" tabIndex={-1} className="pt-4 pb-14 outline-none">
      <BackLink href="/">All notes</BackLink>
      <h1 className="mt-8 text-3xl sm:text-4xl font-semibold tracking-tight">This page doesn&apos;t exist.</h1>
    </main>
  );
}
