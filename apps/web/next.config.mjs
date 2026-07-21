/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  transpilePackages: [
    '@skillproof/shared-types',
    '@skillproof/role-catalogue',
    '@skillproof/project-catalogue',
  ],
};

export default nextConfig;
