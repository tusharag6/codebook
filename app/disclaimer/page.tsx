import type { Metadata } from "next";
import { BackLink } from "@/components/ui/back-link";

export const metadata: Metadata = { title: "Disclaimer" };

export default function Disclaimer() {
  return (
    <main id="main-content" tabIndex={-1} className="pt-4 pb-14 outline-none">
      <BackLink href="/">All notes</BackLink>
      <h1 className="mt-8 text-3xl sm:text-4xl font-semibold tracking-tight">Disclaimer</h1>
      <div className="prose-blog mt-8">
      <p>
        The following notes were created for personal reference and revision purposes for learning a variety of technologies.
        The notes were gathered from various sources; the majority of the content was derived from YouTube, mainly from Chai Aur Code.
        I then provided these notes to ChatGPT, who helped in the detailing, explaining, organizing, and formatting them for better clarity, readability, and understanding.
      </p>
      <p>
        <strong>Note:</strong> These notes are heavily AI-generated and contain probably plagiarized material since they are AI-generated.
        They are not intended for publishing or distribution in any formal capacity but are solely for my personal use and learning.
      </p>
      </div>
    </main>
  );
}
