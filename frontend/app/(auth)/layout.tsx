import { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Autenticação - AutoRPA Studio',
  description: 'Login e registro na plataforma AutoRPA Studio',
};

export default function AuthLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
