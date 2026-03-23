import React, {useEffect, useState} from 'react';
import useBaseUrl from '@docusaurus/useBaseUrl';

function Section({title, items, scoreKey, tone}) {
  return (
    <section className={`nn-section nn-section-${tone}`}>
      <div className="nn-section-header">
        <h2>{title}</h2>
        <p>{scoreKey === 'new_fancy' ? 'Fast-rising, freshly interesting signals.' : 'Items proving they have lasting value and momentum.'}</p>
      </div>
      <div className="nn-card-grid">
        {items.map((item, index) => (
          <article className="nn-card" key={`${item.slug}-${scoreKey}`}>
            <div className="nn-card-topline">
              <span className="nn-rank">#{index + 1}</span>
              <span className="nn-kind">{item.kind}</span>
            </div>
            <h3>
              <a href={useBaseUrl(`/items/${item.slug}`)}>{item.title}</a>
            </h3>
            <p>{item.summary}</p>
            <div className="nn-chip-row">
              {item.domains.map((domain) => (
                <span className="nn-chip" key={domain}>{domain}</span>
              ))}
            </div>
            <dl className="nn-score-grid">
              <div>
                <dt>{scoreKey === 'new_fancy' ? 'Novelty' : 'Rising'}</dt>
                <dd>{item.scores[scoreKey].toFixed(2)}</dd>
              </div>
              <div>
                <dt>Freshness</dt>
                <dd>{item.scores.freshness.toFixed(0)}</dd>
              </div>
              <div>
                <dt>Authority</dt>
                <dd>{item.scores.authority.toFixed(0)}</dd>
              </div>
            </dl>
            <div className="nn-source-row">
              {item.source_names.map((source) => (
                <span className="nn-source" key={source}>{source}</span>
              ))}
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

function flattenOverview(payload) {
  if (payload.overview) {
    return {
      label: 'All Domains',
      newFancy: payload.overview.new_fancy.slice(0, 6),
      provenRising: payload.overview.proven_rising.slice(0, 6),
      snapshotDate: payload.snapshot_date,
    };
  }

  return {
    label: payload.label,
    newFancy: payload.new_fancy.slice(0, 8),
    provenRising: payload.proven_rising.slice(0, 8),
    snapshotDate: payload.snapshot_date,
  };
}

export default function TrendBoard({endpoint}) {
  const resourceUrl = useBaseUrl(endpoint);
  const [payload, setPayload] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    fetch(resourceUrl)
      .then((response) => {
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`);
        }
        return response.json();
      })
      .then((data) => {
        if (active) {
          setPayload(data);
        }
      })
      .catch((reason) => {
        if (active) {
          setError(String(reason));
        }
      });
    return () => {
      active = false;
    };
  }, [resourceUrl]);

  if (error) {
    return <div className="nn-empty">Could not load the latest snapshot: {error}</div>;
  }

  if (!payload) {
    return <div className="nn-empty">Loading the latest snapshot…</div>;
  }

  const board = flattenOverview(payload);

  return (
    <div className="nn-board-shell">
      <div className="nn-hero">
        <div>
          <p className="nn-kicker">Daily editorial watchlist</p>
          <h1>{board.label}</h1>
          <p className="nn-hero-copy">
            Two ranking lenses, one continuously refreshed docs site. This board keeps novelty and durable value separate on purpose.
          </p>
        </div>
        <div className="nn-hero-stats">
          <div>
            <span>Snapshot</span>
            <strong>{board.snapshotDate}</strong>
          </div>
          <div>
            <span>Fresh picks</span>
            <strong>{board.newFancy.length}</strong>
          </div>
          <div>
            <span>Durable risers</span>
            <strong>{board.provenRising.length}</strong>
          </div>
        </div>
      </div>

      <Section title="New & Fancy" items={board.newFancy} scoreKey="new_fancy" tone="warm" />
      <Section title="Proven & Rising" items={board.provenRising} scoreKey="proven_rising" tone="cool" />
    </div>
  );
}

