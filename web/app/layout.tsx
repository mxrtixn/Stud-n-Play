import './globals.css';
import type {Metadata} from 'next';

export const metadata: Metadata = {
  title: 'Stud’n Play — Real life. Real English.',
  icons: {icon: '/assets/stud-logo.png'},
  description: 'Learn English through realistic AI conversations, voice adventures and student competitions.',
};

export default function RootLayout({children}: Readonly<{children: React.ReactNode}>) {
  return <html lang="en"><body>{children}</body></html>;
}
