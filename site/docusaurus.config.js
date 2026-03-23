// @ts-check

const siteUrl = process.env.SITE_URL || "http://localhost:3000";
const baseUrl = process.env.BASE_URL || "/";
const portalHref = process.env.SITE_URL ? `${siteUrl}/` : "/";
const bookReaderHref = process.env.SITE_URL ? `${siteUrl}/book-reader/` : "/book-reader/";

const config = {
  title: "Daily Nuance",
  tagline: "Interesting high-value things, refreshed daily.",
  url: siteUrl,
  baseUrl,
  organizationName: "kelvinLLL",
  projectName: "nuance",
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
      title: "Daily Nuance",
      items: [
        {href: portalHref, label: "Portal", position: "left"},
        {href: bookReaderHref, label: "Book Reader", position: "left"},
        {to: "/", label: "Daily Nuance", position: "left"},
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
            {label: "Portal", href: portalHref},
            {label: "Book Reader", href: bookReaderHref},
            {label: "Daily Nuance", to: "/"},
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
