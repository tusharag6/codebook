import type { NextConfig } from "next";

// Static export for GitHub Pages. distDir keeps the output in build/, which the workflows upload.
const nextConfig: NextConfig = {
  output: "export",
  distDir: "build",
  basePath: "/codebook",
  // Lets a phone on the same Wi-Fi run the page scripts from the dev server.
  allowedDevOrigins: ["192.168.*.*"],
};

export default nextConfig;
