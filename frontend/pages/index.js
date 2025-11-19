import Link from 'next/link';
import Head from 'next/head';
import styles from '@/styles/Home.module.css';

export default function Home({ articles }) {
  return (
    <div className={styles.container}>
      <Head>
        <title>News Flash | Headlines</title>
      </Head>
      <header className={styles.hero}>
        <div>
          <p className={styles.kicker}>Top Stories</p>
          <h1 className={styles.headline}>Stay informed with breaking news and in-depth reporting</h1>
          <p className={styles.subhead}>
            A clean, CNN-inspired experience built with Next.js, backed by a Flask API and instrumented with OpenTelemetry.
          </p>
        </div>
        <div className={styles.heroBadge}>LIVE</div>
      </header>

      <section className={styles.grid}>
        {articles.map((article) => (
          <Link key={article.id} href={`/articles/${article.id}`} className={styles.card}>
            <div>
              <p className={styles.meta}>
                {new Date(article.published_at).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })} ·{' '}
                <span className={styles.tag}>{article.category}</span>
              </p>
              <h2>{article.title}</h2>
              <p className={styles.summary}>{article.summary}</p>
            </div>
            <div className={styles.author}>By {article.author}</div>
          </Link>
        ))}
      </section>
    </div>
  );
}

export async function getServerSideProps() {
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000';
  const res = await fetch(`${apiUrl}/articles`);
  const articles = await res.json();

  return {
    props: { articles },
  };
}
