/** @type {import('next').NextConfig} */
const nextConfig = {
  eslint: {
    ignoreDuringBuilds: true,
  },
  reactStrictMode: true,
  transpilePackages: [
    '@skillproof/shared-types',
    '@skillproof/role-catalogue',
    '@skillproof/project-catalogue',
  ],
};

export default nextConfig;
