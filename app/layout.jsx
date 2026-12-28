import "./globals.css";
export const metadata = { title: "KuniGPT", description: "An independent AI assistant." };
export default function RootLayout({ children }) {
  return <html lang="en"><body>{children}</body></html>;
}