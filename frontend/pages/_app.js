import '@/styles/globals.css';
import { useEffect } from 'react';
import initTelemetry from '@/lib/otel';

function MyApp({ Component, pageProps }) {
  useEffect(() => {
    initTelemetry();
  }, []);

  return <Component {...pageProps} />;
}

export default MyApp;
