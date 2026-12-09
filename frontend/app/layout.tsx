import type { Metadata } from 'next';
import '@fontsource-variable/space-grotesk';
import '@fontsource-variable/inter';
import './globals.css';

export const metadata: Metadata = {title:{default:'AutoVal AI — Intelligent Automotive Valuation',template:'%s · AutoVal AI'},description:'An interactive automotive showroom and machine learning workspace for historical resale valuations.'};
export default function RootLayout({children}:{children:React.ReactNode}){
  return <html lang="en"><body>{children}</body></html>;
}
