import Head from 'next/head';
import Link from 'next/link';
import styles from '@/styles/Article.module.css';

export default function ArticlePage({ article }) {
  return (
    <div className={styles.container}>
      <Head>
        <title>{article.title} | News Flash</title>
      </Head>
      <nav className={styles.nav}>
        <Link href="/">← Back to headlines</Link>
      </nav>
      <p className={styles.meta}>
        {new Date(article.published_at).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })} ·{' '}
        <span className={styles.tag}>{article.category.name}</span>
      </p>
      <h1 className={styles.title}>{article.title}</h1>
      <p className={styles.author}>By {article.author.name}</p>
      <article className={styles.body}>{article.content}</article>
    </div>
  );
}

export async function getServerSideProps({ params }) {
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000';
  const res = await fetch(`${apiUrl}/articles/${params.id}`);

  if (!res.ok) {
    return { notFound: true };
  }

  const article = await res.json();

  return {
    props: { article },
  };
}
