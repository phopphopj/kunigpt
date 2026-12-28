const nextConfig = {
  async rewrites() {
    return { beforeFiles: [{ source: "/", destination: "/chat.html" }], afterFiles: [], fallback: [] };
  }
};
export default nextConfig;
