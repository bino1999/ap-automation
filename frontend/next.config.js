/** @type {import('next').NextConfig} */
const path = require("path");

const nextConfig = {
  reactStrictMode: true,
  swcMinify: true,
  compiler: {
    removeConsole: process.env.NODE_ENV === "production",
  },
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
  },
  images: {
    unoptimized: true,
  },
  pageExtensions: ["ts", "tsx", "js", "jsx"],
  webpack(config) {
    config.resolve.alias["@store"] = path.resolve(__dirname, "store/index.ts");
    config.resolve.alias["@components"] = path.resolve(__dirname, "components/index.ts");
    return config;
  },
};

module.exports = nextConfig;
