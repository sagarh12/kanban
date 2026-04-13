import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Enable static export for serving from backend
  output: "export",
  // Disable fallback to SSR
  distDir: "out",
};

export default nextConfig;
