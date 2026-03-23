// @ts-check

const config = {
  title: "Novel Nuance",
  tagline: "Interesting high-value things, refreshed daily.",
  url: "https://example.com",
  baseUrl: "/",
  organizationName: "novel-nuance",
  projectName: "novel-nuance",
  onBrokenLinks: "throw",
  markdown: {
    hooks: {
      onBrokenMarkdownLinks: "warn",
    },
  },
  staticDirectories: ["static", "../generated"],
  presets: [
    [
      "classic",
      {
        docs: {
          path: "../generated/docs",
          routeBasePath: "/",
          sidebarPath: require.resolve("./sidebars.js"),
        },
        blog: false,
        theme: {
          customCss: require.resolve("./src/css/custom.css"),
        },
      },
    ],
  ],
  themeConfig: {
    navbar: {
      title: "Novel Nuance",
      items: [
        {to: "/", label: "Home", position: "left"},
        {to: "/domains/ai", label: "AI", position: "left"},
        {to: "/domains/programming", label: "Programming", position: "left"},
        {to: "/domains/psychology", label: "Psychology", position: "left"},
        {to: "/daily/latest", label: "Daily", position: "left"},
        {to: "/methodology", label: "Methodology", position: "right"}
      ],
    },
    footer: {
      style: "dark",
      links: [
        {
          title: "Navigate",
          items: [
            {label: "Home", to: "/"},
            {label: "Daily", to: "/daily/latest"},
            {label: "Methodology", to: "/methodology"},
          ],
        },
      ],
      copyright: "Novel Nuance tracks interesting things with daily snapshots and explainable rankings.",
    },
    colorMode: {
      defaultMode: "light",
      disableSwitch: true,
      respectPrefersColorScheme: false,
    },
  },
};

module.exports = config;
